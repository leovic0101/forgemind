import json, unittest
from pathlib import Path

class Workspace(unittest.TestCase):
    def test_docs_match_spec(self):
        self.assertEqual(Path("docs/requirements.md").read_bytes(), Path("specs/001-local-print/spec.md").read_bytes())

    def test_speckit_discovery(self):
        names = {"speckit."+n for n in "analyze checklist clarify constitution implement plan specify tasks taskstoissues".split()}
        for f in ("ForgeMind.code-workspace", ".vscode/settings.json"):
            obj=json.loads(Path(f).read_text())
            settings=obj.get("settings",obj)
            for folder in (".github/agents","../shared-copilot/agents"):
                self.assertTrue(settings["chat.agentFilesLocations"][folder])
            self.assertTrue(settings["chat.promptFilesLocations"][".github/prompts"])
            for name in names:
                self.assertTrue(Path(".github/agents",name+".agent.md").is_file())
                self.assertIn("agent: "+name+"\n",Path(".github/prompts",name+".prompt.md").read_text())
