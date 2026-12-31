"""Codex 本机事件 → 活动状态。只缓存事件编号、时间与固定标签，不缓存问题、答案或命令。"""
import json
import os
import re

START = {"task_started", "turn_started"}
END = {"task_complete", "task_completed", "turn_complete", "turn_completed", "turn_aborted",
       "task_aborted", "turn_failed", "task_failed", "turn_cancelled", "turn_canceled"}
QUESTION = {"request_user_input_async", "request_user_input", "ask_user_question"}
APPROVAL = {"request_permissions", "request_permission", "request_approval", "exec_approval_request",
            "apply_patch_approval_request", "approval_request", "approval_requested", "permissions_request",
            "command_execution_request_approval", "file_change_request_approval"}
RESOLVED = {"approval_response", "approval_resolved", "exec_approval_response", "apply_patch_approval_response",
            "request_permissions_response", "request_user_input_response", "user_input_response",
            "server_request_resolved", "request_resolved"}
AGENTS = {"spawn_agent", "followup_task", "send_input", "send_message", "wait_agent", "wait",
          "close_agent", "interrupt_agent", "resume_agent", "list_agents"}
DONE = {"completed", "complete", "failed", "errored", "error", "shutdown", "closed", "not_found",
        "cancelled", "canceled", "interrupted", "aborted", "idle", "stopped"}


def obj(value):
    if isinstance(value, str) and len(value) <= 100000:
        try:
            value = json.loads(value)
        except (ValueError, RecursionError):
            return {}
    return value if isinstance(value, dict) else {}


def ident(value):
    return str(value)[:160] if isinstance(value, (str, int)) else ""


def key(p):
    for field in ("call_id", "request_id", "approval_id", "id"):
        if field in p and ident(p[field]):
            return ident(p[field])
    return ""


def meta(c, p):
    sub = obj(p.get("source")).get("subagent")
    spawn = obj(obj(sub).get("thread_spawn"))
    c["id"] = ident(p.get("id") or p.get("session_id"))
    c["parent"] = ident(p.get("parent_thread_id") or spawn.get("parent_thread_id"))
    c["guardian"] = p.get("thread_source") == "guardian_review" or obj(sub).get("other") == "guardian" or sub == "guardian"
    c["internal"] = (p.get("thread_source") in ("guardian_review", "review", "memory_consolidation")
                     or obj(sub).get("other") in ("guardian", "review", "memory_consolidation")
                     or sub in ("review", "guardian", "memory_consolidation"))
    c["child"] = bool(sub or p.get("thread_source") == "subagent" or
                      (c["parent"] and not p.get("forked_from_id") and p.get("thread_source") != "user"))


def reply(c, p):
    # 异步提问的工具返回值只确认已投递。真正的回答里有原调用编号。
    for part in p.get("content") or []:
        text = obj(part).get("text")
        tag = "<send_user_message_question_reply>"
        if not isinstance(text, str) or not text.lstrip().startswith(tag):
            continue
        try:
            rows = json.loads(text.split(tag, 1)[1].split("</", 1)[0])
            for row in rows:
                item = row.get("questionItemId")
                item = json.loads(item) if isinstance(item, str) else item
                if isinstance(item, list) and len(item) >= 2 and item[0] == "request_user_input_async":
                    c["wait"].pop(ident(item[1]), None)
        except (ValueError, TypeError, AttributeError, RecursionError):
            continue


def tool_name(p):
    name = str(p.get("name") or "").rsplit(".", 1)[-1].split("__")[-1]
    namespace = str(p.get("namespace") or "")
    if name == "exec":
        m = re.search(r"\btools\.([\w]+)\s*\(", str(p.get("input") or "")[:4096])
        if m and m[1] not in QUESTION | APPROVAL:
            name = m[1]
    if "cua_repl" in namespace or "cua_repl" in name:
        return "computer"
    if name.startswith("web__") or namespace == "web":
        return "web_search"
    return name


def action(name, describe):
    if name in AGENTS:
        return ("help", "等帮手完成" if name in ("wait_agent", "wait") else "协调帮手")
    if name == "computer":
        return ("tool", "操作电脑")
    if name in ("write_stdin", "shell_command", "shell_call"):
        return ("run", "运行命令")
    if name in ("read_file", "list_dir", "grep_files"):
        return ("read", "翻资料")
    if name == "sleep":
        return ("think", "等待任务")
    return describe(name, None)


def agent_status(c, agent, status, at):
    aid = ident(agent)
    if not aid:
        return
    if isinstance(status, dict):
        status = status.get("status") or next(iter(status), "")
    label = str(status).lower().replace("-", "_")
    if label in DONE:
        c["agents"][aid] = [False, at]
    elif label in ("running", "pending", "pending_init", "in_progress", "busy", "waiting"):
        c["agents"][aid] = [True, at]


def agent_result(c, name, target, result, at):
    if result.get("error") or result.get("success") is False:
        return
    aid = result.get("agent_id") or result.get("new_thread_id") or target
    if name in ("spawn_agent", "resume_agent", "followup_task", "send_input"):
        if ident(aid) != c.get("id"):
            agent_status(c, aid, "running", at)
    elif name in ("close_agent", "interrupt_agent"):
        agent_status(c, aid, "closed", at)
        return
    status = result.get("status") or result.get("agent_statuses") or result.get("statuses")
    if isinstance(status, dict) and not aid:
        for k, v in status.items():
            agent_status(c, k, v, at)
    elif status:
        agent_status(c, aid, status, at)
    for entry in result.get("agents") or result.get("agent_states") or []:
        entry = obj(entry)
        agent_status(c, entry.get("agent_id") or entry.get("thread_id") or entry.get("id"), entry.get("status"), at)


def item_event(c, item, started, at):
    """兼容只在 item_started / item_completed 上报的结构化事件。"""
    kind = re.sub(r"(?<!^)(?=[A-Z])", "_", str(item.get("type"))).lower()
    cid = key(item)
    if kind in APPROVAL | QUESTION and cid:
        if started:
            c["wait"].setdefault(cid, [kind, at])
        elif kind != "request_user_input_async":
            c["wait"].pop(cid, None)
    elif kind in ("collab_agent_tool_call", "collab_tool_call") and not started:
        tool = str(item.get("tool", "")).replace("_", "").lower()
        for aid in item.get("receiver_thread_ids") or item.get("receiverThreadIds") or []:
            if tool in ("spawnagent", "resumeagent", "closeagent"):
                agent_status(c, aid, "closed" if tool == "closeagent" else "running", at)
        states = obj(item.get("agents_states") or item.get("agentsStates"))
        for aid, value in states.items():
            agent_status(c, aid, value, at)
    else:
        return False
    return True


def update(rec, kind, p, at, describe):
    c = rec.setdefault("cx", {"wait": {}, "agents": {}, "calls": {}})
    name = p.get("type")
    if kind == "session_meta":
        meta(c, p)
        return
    if kind == "turn_context":
        c["automatic"] = p.get("approvals_reviewer") == "auto_review"
        return
    if kind not in ("response_item", "event_msg"):
        return
    turn = ident(p.get("turn_id"))
    if kind == "event_msg" and name in START:
        if turn and rec.get("open") and turn == c.get("turn"):
            return
        c.update(turn=turn, wait={}, calls={}, agents={}, active=at, automatic=False)
        rec.update(open=True, since=at, doing=("think", "思考"))
        return
    if turn and c.get("turn") and turn != c["turn"]:
        return
    if kind == "event_msg" and name in END:
        c.update(wait={}, calls={}, agents={}, active=at)
        rec.update(open=False, since=at, doing=("think", "思考"))
        return
    if not rec.get("open"):
        return
    cid = key(p)
    if kind == "event_msg":
        if name in ("item_started", "item_completed"):
            if not item_event(c, obj(p.get("item")), name == "item_started", at):
                return
        elif name in RESOLVED:
            if cid:
                c["wait"].pop(cid, None)
            elif len(c["wait"]) == 1:
                c["wait"].clear()
        elif name in APPROVAL | QUESTION:
            c["wait"].setdefault(cid or str(at), [name, at])
        elif name in ("collab_agent_spawn_end", "agent_spawn_end", "collab_resume_end"):
            agent_result(c, "spawn_agent", p.get("receiver_thread_id"), p, at)
        elif name in ("collab_close_end", "agent_closed", "collab_agent_close_end"):
            agent_status(c, p.get("receiver_thread_id") or p.get("agent_id"), "closed", at)
        elif name in ("collab_waiting_end", "agent_status", "agent_status_update"):
            agent_result(c, "wait_agent", None, p, at)
        elif name not in ("agent_message", "agent_reasoning", "exec_command_begin", "exec_command_end",
                           "web_search_begin", "patch_apply_begin"):
            return
        else:
            rec["doing"] = {"agent_message": ("reply", "写回复"), "exec_command_begin": ("run", "运行命令"),
                            "web_search_begin": ("web", "上网查资料"), "patch_apply_begin": ("write", "写文件")
                            }.get(name, ("think", "思考"))
    elif name in ("custom_tool_call", "function_call"):
        tool = tool_name(p)
        if tool in QUESTION | APPROVAL:
            c["wait"].setdefault(cid or str(at), [tool, at])
        elif tool in AGENTS:
            args = obj(p.get("arguments"))
            c["calls"][cid] = [tool, ident(args.get("id") or args.get("agent_id"))]
        rec["doing"] = action(tool, describe)
    elif name in ("custom_tool_call_output", "function_call_output"):
        if cid in c["wait"]:
            result = obj(p.get("output"))
            if c["wait"][cid][0] != "request_user_input_async" or result.get("accepted") is not True:
                del c["wait"][cid]
        if cid in c["calls"]:
            tool, target = c["calls"].pop(cid)
            agent_result(c, tool, target, obj(p.get("output")), at)
        rec["doing"] = ("think", "思考")
    elif name == "message" and p.get("role") == "user":
        reply(c, p)
    elif name == "message" and p.get("role") == "assistant":
        rec["doing"] = ("reply", "写回复")
    elif name == "reasoning":
        rec["doing"] = ("think", "思考")
    elif name in ("web_search_call", "local_shell_call", "shell_call", "image_generation_call"):
        rec["doing"] = action(name, describe)
    else:
        return
    c["active"] = at


def sessions(files, now, hot, stale):
    """按根会话聚合。子会话自己的结束事件优先于较早的派发记录。"""
    nodes, edges, signals, archived = {}, {}, {}, set()
    for path, rec in files.items():
        c = rec.get("cx")
        if not c or now - rec.get("at", 0) >= hot:
            continue
        sid = c.get("id") or path
        if "archived_sessions" in path.split(os.sep):
            archived.add(sid)
            continue
        nodes[sid] = rec
        if c.get("parent") and c.get("child"):
            edges[sid] = c["parent"]
        for aid, (active, when) in c["agents"].items():
            if aid != sid and when >= signals.get(aid, (False, 0))[1]:
                signals[aid] = active, when
                edges[aid] = sid

    result = {}
    def root(sid):
        seen = set()
        while sid in edges and sid not in seen:
            seen.add(sid)
            sid = edges[sid]
        return sid

    for sid, rec in nodes.items():
        c = rec["cx"]
        if sid in edges or c.get("internal") or c.get("child") or not rec.get("since"):
            continue
        result[sid] = dict(id=sid, name=rec.get("cwd") or "Codex 任务", since=rec["since"],
                           helpers=[], state="idle", doing=("think", "思考"), size=rec.get("size", 0), alerts=[])
    for sid in dict.fromkeys([*nodes, *signals]):
        parent = root(sid)
        s = result.get(parent)
        if not s or (sid in archived and sid not in nodes):
            continue
        rec = nodes.get(sid, {})
        c = rec.get("cx", {})
        if c.get("internal"):
            continue
        when = c.get("active", 0)
        signal, reported = signals.get(sid, (False, 0))
        active = rec.get("open", False)
        if reported > when or (reported == when and not signal):
            active, when = signal, reported
        # 父任务结束、取消或开始新一轮后，上一轮的子任务可能没来得及写结束事件。
        if sid != parent and when < nodes[parent]["since"]:
            continue
        if sid != parent and not nodes[parent].get("open") and when <= nodes[parent]["since"]:
            continue
        waits = {key: value for key, value in c.get("wait", {}).items()
                 if not (value[0] in APPROVAL and c.get("automatic"))}
        if not active or (not waits and now - when >= stale):
            continue
        if sid != parent:
            s["helpers"].append(sid)
        if s["state"] == "idle" or (sid == parent and s["state"] == "busy"):
            s.update(state="busy", since=rec.get("since") or when,
                     doing=rec.get("doing") if sid == parent else ("help", "协调帮手"))
        for call, (tool, started) in waits.items():
            s["alerts"].append((sid, call, started))
            if s["state"] != "waiting" or started >= s["since"]:
                label = "等你确认" if tool in APPROVAL else "等你回复"
                s.update(state="waiting", since=started, doing=("ask", ("帮手" if sid != parent else "") + label))
    return list(result.values())


def review_status(files, now):
    """只根据实际审核线程判断。开启自动审核或申请提权都不足以认定正在审核。"""
    ended = False
    for path, rec in files.items():
        c = rec.get("cx", {})
        if not c.get("guardian") or "archived_sessions" in path.split(os.sep):
            continue
        age = now - c.get("active", 0)
        if rec.get("open") and 0 <= age < 90:
            return "active"
        if not rec.get("open") and 0 <= age < 10:
            ended = True
    return "ended" if ended else ""
