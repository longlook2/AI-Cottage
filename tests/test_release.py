"""Make sure the scanner also checks new filenames and provider-independent secrets."""
from pathlib import Path
import importlib.util
import unittest

class ReleaseGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=Path(__file__).resolve().parents[1]/"scripts"/"check_release.py"
        spec=importlib.util.spec_from_file_location("release_check",path)
        cls.tool=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.tool)

    def test_unreviewed_sources_denied(self):
        for name in ("local.py","private_notes.py","tests/test_private.py","unknown.pyw"):
            with self.subTest(name=name):
                self.assertFalse(self.tool.allowed(name))

    def test_assignment_patterns(self):
        import re
        for field in ("api_key","API-KEY","NotionToken","GITHUB_TOKEN","database_password",
                      "custom_access_secret","clientSecret","BearerToken","apiKey","secret"):
            for sample in (f"{field} = 'DEMO_variable123'", f'"{field}": "DEMO_variable123"'):
                with self.subTest(field=field, sample=sample):
                    self.assertTrue(any(re.search(p,sample) for p in self.tool.RULES.values()))
        sample="API_KEY"+" = 'short-value'"
        self.assertTrue(any(re.search(p,sample) for p in self.tool.RULES.values()))


class WindowsPackages(unittest.TestCase):
    setUpClass = classmethod(lambda cls: ReleaseGuard.setUpClass())

    def test_windows_package_has_current_version(self):
        from src.core import cottage
        from windows import build
        self.assertEqual(build.NAME, "AI-Cottage-v"+cottage.VERSION)
        compiler_source = (build.ROOT/"windows"/"Setup.cs").read_text(encoding="utf-8")
        self.assertIn('const string Folder = "AI-Cottage-'+cottage.VERSION+'";', compiler_source)
        self.assertIn('AssemblyVersion("'+cottage.VERSION.split("-")[0]+'.0")', compiler_source)

    def test_programs_carry_our_name_and_version(self):
        """签名要求每个自己编译的程序都写明产品名和同一个版本号。"""
        from src.core import build_helper
        from src.core import cottage
        import tempfile
        from windows import build, test_bundle as qa
        for path in (build.ROOT/"windows/Setup.cs", cottage.ROOT/"windows/ApprovalWatch.cs"):
            code = path.read_text(encoding="utf-8")
            for line in ('AssemblyProduct("AI Cottage")', 'AssemblyCompany("AI Cottage Contributors")',
                         'AssemblyVersion("'+cottage.VERSION.split("-")[0]+'.0")'):
                self.assertTrue("[assembly: "+line+"]" in code, path.name+" 缺 "+line)
        if not build_helper.tools():
            self.skipTest("这台电脑没有编译器")
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(build_helper.build(folder))
            qa.verify_program(Path(folder, "ApprovalWatch.exe"), cottage.VERSION)
            self.assertRaises(ValueError, qa.verify_program, Path(folder, "ApprovalWatch.exe"), "9.9.9-beta")

    def test_packages_include_every_module_they_import(self):
        """源码里能用、装好后却少一个文件，那个按钮就点了没反应。"""
        import ast
        from src.core import cottage
        from windows import build
        shipped = {n for n in ReleaseGuard.tool.FIXED if build.shipped(n)}
        self.assertIn("open.pyw", shipped)
        self.assertIn("src/core/app.py", shipped)
        self.assertFalse(build.shipped("tests/test_app.py"))
        for name in sorted(shipped):
            for node in ast.walk(ast.parse((cottage.ROOT/name).read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    modules = [node.module + "." + a.name for a in node.names]
                elif isinstance(node, ast.Import):
                    modules = [a.name for a in node.names]
                else:
                    continue
                for module in modules:
                    if module.startswith("src."):
                        path = module.replace(".", "/")
                        self.assertTrue(path+".py" in shipped or path.rpartition("/")[0]+".py" in shipped,
                                        f"{name} imports missing {module}")
        self.assertIn("windows/ApprovalWatch.cs", build.DOCS)  # build_helper 要用它生成检查程序

    def test_feature_packages_and_dynamic_modules_ship(self):
        import importlib
        from windows import build
        from src.core import nook
        from src.i18n.translations import LANGUAGES
        paths = {p for p in ReleaseGuard.tool.FIXED if build.shipped(p)}
        for group in ("core", "ui", "residents", "team", "life", "activities", "usage", "i18n", "art"):
            self.assertIn(f"src/{group}/__init__.py", paths)
            self.assertFalse(ReleaseGuard.tool.allowed(f"src/{group}/private.py"))
        for key, target in nook.PARTS:
            module, _, cls = target.rpartition(".")
            self.assertIn(module.replace(".", "/") + ".py", paths)
            self.assertEqual(getattr(importlib.import_module(module), cls).key, key)
        for lang in LANGUAGES:
            if lang != "zh":
                self.assertIn(f"src/i18n/tale_{lang}.py", paths)
            if lang not in ("zh", "en"):
                self.assertIn(f"src/i18n/lang_{lang}.py", paths)

    def test_ci_checks_the_folder_it_built(self):
        workflow = Path(__file__).resolve().parents[1]/".github/workflows/test.yml"
        commands = [line.strip() for line in workflow.read_text(encoding="utf-8").splitlines()]
        self.assertIn("- run: python windows/build.py ../release", commands)
        self.assertIn("- run: python windows/test_bundle.py ../release", commands)

    def test_integrity_manifest_must_cover_all_distinct_builds(self):
        from windows import test_bundle as qa
        from tempfile import TemporaryDirectory
        import hashlib
        with TemporaryDirectory() as name:
            folder = Path(name)
            outputs = [folder/n for n in ("setup.exe", "portable.zip", "source.zip")]
            for path in outputs:
                path.write_bytes(path.name.encode())
            sums = folder/"SHA256SUMS.txt"
            rows = [hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in outputs]
            for invalid in (rows[:-1], rows+rows[:1], rows[:1]+rows[:1]+rows[2:]):
                sums.write_text("".join(invalid), encoding="ascii")
                self.assertRaises(ValueError, qa.verify_checksums, sums, outputs)
            sums.write_text("".join(rows), encoding="ascii")
            qa.verify_checksums(sums, outputs)
            outputs[1].write_bytes(b"changed")
            self.assertRaises(ValueError, qa.verify_checksums, sums, outputs)

    def test_portable_copy_matches_installer_without_saves(self):
        from windows import build, test_bundle as qa
        import io
        import zipfile

        def archive(contents):
            stream = io.BytesIO()
            with zipfile.ZipFile(stream, "w") as z:
                for path, data in contents.items():
                    z.writestr(path, data)
            return self.enterContext(zipfile.ZipFile(stream))

        installer = archive({"app/open.pyw": b"main", "runtime/pythonw.exe": b"py", "AI Cottage.exe": b"launcher"})
        good = {"open.pyw": b"main", "runtime/pythonw.exe": b"py", "Start.cmd": build.START, "portable.txt": build.MARK}
        qa.verify_portable(installer, archive(good))
        for extra in ({"SETTINGS.json": b"{}"}, {"open.pyw": b"changed"}, {"runtime/pythonw.exe": b"old"},
                      {"portable.txt": b""}, {"Start.cmd": b"bad"}, {"team_private/last.bin": b"sample"}):
            with self.subTest(names=list(extra)):
                self.assertRaises(ValueError, qa.verify_portable, installer, archive(good | extra))
        del good["portable.txt"]
        self.assertRaises(ValueError, qa.verify_portable, installer, archive(good))
