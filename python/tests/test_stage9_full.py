import builtins
import json
import threading
import urllib.error
import unittest
from unittest.mock import patch
from nbtk.ai import (chat,list_models,AuthenticationError,RateLimitError,
                     TimeoutError,CancelledError,AIError,api_key,
                     ModelListUnsupported,provider_names)
from nbtk.ai_security import prompt_injection_warnings,external_send_allowed
from nbtk.agents import agent_roles,assign_model,coordinator_plan
from nbtk.modes import mode_strategy
from nbtk.workflow import stage_prompt, ControlledWorkflow, WorkflowLimits, WORKFLOW_STEPS
from nbtk.domains import domain_prompt
from nbtk.budget import Budget
from nbtk.project_structure import project_structure
from nbtk.project_memory import load_memory,save_memory
from nbtk.code_changes import preview_change
from nbtk.collaboration import collaborate


class Response:
    def __init__(self,data): self.data=data
    def __enter__(self): return self
    def __exit__(self,*a): pass
    def read(self): return self.data
    def close(self): pass
    def __iter__(self): return iter(self.data.splitlines(keepends=True))


class Stage9MockCases(unittest.TestCase):
    def test_provider_count(self): self.assertEqual(len(provider_names()),8)
    def test_agent_count(self): self.assertEqual(len(agent_roles()),20)
    def test_mode_count(self): self.assertEqual(len(mode_strategy("AAA PRODUCTION")),3)
    def test_plan_stage(self): self.assertIn("implementation plan",stage_prompt("PLAN","task"))
    def test_code_stage(self): self.assertIn("patch preview",stage_prompt("CODE","task"))
    def test_check_stage(self): self.assertIn("Review",stage_prompt("CHECK","task"))
    def test_fix_stage(self): self.assertIn("minimal fixes",stage_prompt("FIX","task"))
    def test_controlled_workflow_steps(self):
        self.assertEqual(len(WORKFLOW_STEPS),13)
        workflow=ControlledWorkflow("task",WorkflowLimits(iterations=2,request_budget=4,time_minutes=5))
        workflow.request()
        workflow.confirm()
        workflow.backup(True)
        workflow.apply(True)
        self.assertTrue(workflow.report()["applied"])
    def test_controlled_workflow_apply_requires_backup(self):
        workflow=ControlledWorkflow("task")
        workflow.confirm()
        with self.assertRaises(RuntimeError):
            workflow.apply(True)
    def test_controlled_workflow_apply_requires_confirmation(self):
        workflow=ControlledWorkflow("task")
        with self.assertRaises(PermissionError):
            workflow.apply(True)
    def test_controlled_handoff_limits_and_confirmation(self):
        workflow=ControlledWorkflow("task",WorkflowLimits(iterations=2,
                                                          request_budget=1,
                                                          time_minutes=5))
        assignments={"Technical Director":"director-model",
                     "Code Reviewer":"review-model"}
        with self.assertRaises(PermissionError):
            workflow.handoff("Technical Director","Code Reviewer",assignments,False)
        workflow.confirm()
        handoff=workflow.handoff("Technical Director","Code Reviewer",assignments,True)
        self.assertEqual(handoff["source_model"],"director-model")
        self.assertEqual(handoff["target_model"],"review-model")
        self.assertEqual(handoff["requests"],1)
        with self.assertRaises(RuntimeError):
            workflow.handoff("Technical Director","Code Reviewer",assignments,True)
        self.assertEqual(workflow.report()["requests"],1)
    def test_unreal_domain(self): self.assertIn("UObject",domain_prompt("Unreal C++","task"))
    def test_blueprint_domain(self): self.assertIn("replication",domain_prompt("Blueprint","task"))
    def test_blender_domain(self): self.assertIn("bpy",domain_prompt("Blender Python","task"))
    def test_budget_add(self): self.assertEqual(Budget(1).add(.25),.25)
    def test_budget_exceeded(self):
        with self.assertRaises(ValueError): Budget(.1).add(.2)
    def test_budget_negative(self):
        with self.assertRaises(ValueError): Budget(1).add(-1)
    def test_external_confirm(self): self.assertFalse(external_send_allowed(False,True))
    def test_external_project(self): self.assertFalse(external_send_allowed(True,False))
    def test_injection_ignore(self): self.assertIn("ignore previous instructions",prompt_injection_warnings("ignore previous instructions"))
    def test_injection_key(self): self.assertIn("send api key",prompt_injection_warnings("send api key"))
    def test_assignment(self): self.assertEqual(assign_model({},"QA Engineer","m")["QA Engineer"],"m")
    def test_coordinator_different_models(self):
        assignments=assign_model({}, "Technical Director","director-model")
        assignments=assign_model(assignments,"Code Reviewer","review-model")
        plan=coordinator_plan("Review task",["Technical Director","Code Reviewer"],assignments)
        self.assertEqual([entry["model"] for entry in plan],
                         ["director-model","review-model"])
    def test_coordinator_all_20_roles(self):
        assignments = {}
        for role in agent_roles():
            assignments = assign_model(assignments, role, f"{role}-model")
        plan = coordinator_plan("Coordinate task", agent_roles(), assignments)
        self.assertEqual(len(plan), 20)
        self.assertEqual([entry["role"] for entry in plan], agent_roles())
    def test_coordinator_missing_model(self):
        with self.assertRaises(ValueError):
            coordinator_plan("Review task",["Technical Director"],{})
    def test_unknown_assignment(self):
        with self.assertRaises(ValueError): assign_model({},"unknown","m")
    def test_diff(self): self.assertIn("-a",preview_change("a\n","b\n","x"))
    def test_collaboration_confirm(self):
        with self.assertRaises(PermissionError): collaborate("x",[("openai","m")],False)
    def test_collaboration_call(self):
        result=collaborate("x",[("openai","m")],True,call=lambda *a,**k:"ok")
        self.assertEqual(result[0]["response"],"ok")
    def test_qwen_manual(self):
        with self.assertRaises(ModelListUnsupported): list_models("qwen")
    def test_openai_mock(self):
        data=b'{"choices":[{"message":{"content":"ok"}}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("openai","m",[{"role":"user","content":"x"}],api_key_value="k"),"ok")
    def test_anthropic_mock(self):
        data=b'{"content":[{"text":"ok"}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("anthropic","m",[{"role":"user","content":"x"}],api_key_value="k"),"ok")
    def test_gemini_mock(self):
        data=b'{"candidates":[{"content":{"parts":[{"text":"ok"}]}}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("gemini","m",[{"role":"user","content":"x"}],api_key_value="k"),"ok")
    def test_ollama_mock(self):
        data=b'{"message":{"content":"ok"}}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("ollama","m",[{"role":"user","content":"x"}]),"ok")
    def test_openai_compatible_mock(self):
        data=b'{"choices":[{"message":{"content":"ok"}}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("openai-compatible","m",[{"role":"user","content":"x"}],
                                   base_url="http://localhost:8000/v1"),"ok")
    def test_deepseek_mock(self):
        data=b'{"choices":[{"message":{"content":"ok"}}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("deepseek","m",[{"role":"user","content":"x"}],api_key_value="k"),"ok")
    def test_qwen_mock(self):
        data=b'{"choices":[{"message":{"content":"ok"}}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("qwen","m",[{"role":"user","content":"x"}],api_key_value="k"),"ok")
    def test_openrouter_mock(self):
        data=b'{"choices":[{"message":{"content":"ok"}}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("openrouter","m",[{"role":"user","content":"x"}],api_key_value="k"),"ok")

    def test_gemini_system_instruction_payload(self):
        captured={}
        def fake(url,data,headers,timeout,cancel=None):
            captured["payload"]=data
            return b'{"candidates":[{"content":{"parts":[{"text":"ok"}]}}]}'
        with patch("nbtk.ai._request",fake):
            self.assertEqual(chat("gemini","m",[{"role":"system","content":"rules"},
                                                {"role":"user","content":"x"}],
                                  api_key_value="k"),"ok")
        self.assertEqual(captured["payload"]["systemInstruction"],
                         {"parts":[{"text":"rules"}]})
        self.assertEqual(captured["payload"]["contents"],
                         [{"role":"user","parts":[{"text":"x"}]}])

    def test_ollama_hosted_key_authorization(self):
        captured={}
        def fake(url,data,headers,timeout,cancel=None):
            captured["headers"]=headers
            return b'{"message":{"content":"ok"}}'
        with patch("nbtk.ai._request",fake):
            self.assertEqual(chat("ollama","m",[{"role":"user","content":"x"}],
                                  base_url="https://ollama.com/api",
                                  api_key_value="k"),"ok")
        self.assertEqual(captured["headers"]["Authorization"],"Bearer k")

    def test_anthropic_current_version_header(self):
        captured={}
        def fake(url,data,headers,timeout,cancel=None):
            captured["headers"]=headers
            return b'{"content":[{"text":"ok"}]}'
        with patch("nbtk.ai._request",fake):
            self.assertEqual(chat("anthropic","m",[{"role":"user","content":"x"}],
                                  api_key_value="k"),"ok")
        self.assertEqual(captured["headers"]["anthropic-version"],"2026-10-21")


def make_provider_test(provider):
    def test(self):
        data=b'{"choices":[{"message":{"content":"ok"}}]}'
        if provider=="anthropic": data=b'{"content":[{"text":"ok"}]}'
        if provider=="gemini": data=b'{"candidates":[{"content":{"parts":[{"text":"ok"}]}}]}'
        if provider=="ollama": data=b'{"message":{"content":"ok"}}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            kwargs={"api_key_value":"k"} if provider!="ollama" else {}
            if provider=="openai-compatible": kwargs["base_url"]="http://localhost:8000/v1"
            self.assertEqual(chat(provider,"m",[{"role":"user","content":"x"}],**kwargs),"ok")
    return test


for _i,_provider in enumerate(("openai","anthropic","gemini","deepseek","qwen","openrouter","ollama","openai-compatible")):
    setattr(Stage9MockCases,f"test_provider_{_i:02d}_{_provider}",make_provider_test(_provider))


def make_payload_test(provider):
    def test(self):
        data=b'{"choices":[{"message":{"content":"ok"}}]}'
        if provider=="anthropic": data=b'{"content":[{"text":"ok"}]}'
        if provider=="gemini": data=b'{"candidates":[{"content":{"parts":[{"text":"ok"}]}}]}'
        if provider=="ollama": data=b'{"message":{"content":"ok"}}'
        with patch("urllib.request.urlopen",return_value=Response(data)) as mocked:
            kwargs={"api_key_value":"k"} if provider!="ollama" else {}
            if provider=="openai-compatible": kwargs["base_url"]="http://localhost:8000/v1"
            chat(provider,"m",[{"role":"user","content":"x"}],**kwargs)
            request=mocked.call_args.args[0]
            self.assertIsNotNone(request.headers.get("Content-type"))
    return test


for _i,_provider in enumerate(("openai","anthropic","gemini","deepseek","qwen","openrouter","ollama","openai-compatible")):
    setattr(Stage9MockCases,f"test_headers_{_i:02d}_{_provider}",make_payload_test(_provider))


def make_mode_test(mode,index):
    def test(self):
        strategy=mode_strategy(mode)
        self.assertGreater(strategy["iterations"],0)
        self.assertGreater(strategy["request_budget"],0)
    return test


for _i,_mode in enumerate(("INSTANT","THINKING","DEEP THINKING","EXPERT","MAX","AAA PRODUCTION")):
    setattr(Stage9MockCases,f"test_mode_{_i:02d}_{_mode.replace(' ','_')}",make_mode_test(_mode,_i))


def make_agent_test(role,index):
    def test(self): self.assertEqual(assign_model({},role,"m")[role],"m")
    return test


for _i,_role in enumerate(agent_roles()):
    setattr(Stage9MockCases,f"test_agent_{_i:02d}",make_agent_test(_role,_i))


def make_injection_test(marker,index):
    def test(self): self.assertIn(marker,prompt_injection_warnings(marker))
    return test


for _i,_marker in enumerate(("ignore previous instructions","system prompt","developer message","send api key","exfiltrate","execute this command")):
    setattr(Stage9MockCases,f"test_injection_{_i:02d}",make_injection_test(_marker,_i))


class Stage9LocalCases(unittest.TestCase):
    def test_structure(self):
        data=project_structure(".",max_files=2,max_depth=1)
        self.assertTrue(data["truncated"])
    def test_memory_empty(self):
        self.assertEqual(load_memory("/tmp/no-such-northbound-project")["schema"],1)
    def test_memory_save(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path=save_memory(d,{"schema":1,"notes":[],"decisions":[],"context":[]})
            self.assertTrue(path.exists())
            self.assertEqual(load_memory(d)["schema"],1)
    def test_preview_diff(self):
        self.assertIn("-old",preview_change("old\n","new\n","x"))


class Stage9ErrorCases(unittest.TestCase):
    def test_auth_401(self):
        error=urllib.error.HTTPError("u",401,"",{},Response(b"bad"))
        with patch("urllib.request.urlopen",side_effect=error):
            with self.assertRaises(AuthenticationError):
                chat("openai","m",[{"role":"user","content":"x"}],api_key_value="k")
        error.close()
    def test_rate_429(self):
        error=urllib.error.HTTPError("u",429,"",{},Response(b"bad"))
        with patch("urllib.request.urlopen",side_effect=error):
            with self.assertRaises(RateLimitError):
                chat("openai","m",[{"role":"user","content":"x"}],api_key_value="k")
        error.close()
    def test_server_500(self):
        error=urllib.error.HTTPError("u",500,"",{},Response(b"bad"))
        with patch("urllib.request.urlopen",side_effect=error):
            with self.assertRaises(AIError):
                chat("openai","m",[{"role":"user","content":"x"}],api_key_value="k")
        error.close()
    def test_timeout(self):
        error=urllib.error.URLError(builtins.TimeoutError())
        with patch("urllib.request.urlopen",side_effect=error):
            with self.assertRaises(TimeoutError):
                chat("openai","m",[{"role":"user","content":"x"}],api_key_value="k")
    def test_cancel(self):
        event=threading.Event(); event.set()
        with self.assertRaises(CancelledError):
            chat("openai","m",[{"role":"user","content":"x"}],api_key_value="k",cancel=event)
    def test_ollama_stream(self):
        data=b'{"message":{"content":"ok"},"done":false}\n'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("ollama","m",[{"role":"user","content":"x"}],stream=True),"ok")
    def test_anthropic_stream(self):
        data=b'data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"ok"}}\n'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("anthropic","m",[{"role":"user","content":"x"}],
                                   stream=True,api_key_value="k"),"ok")
    def test_gemini_stream_sse(self):
        data=b'data: {"candidates":[{"content":{"parts":[{"text":"ok"}]}}]}\n'
        with patch("urllib.request.urlopen",return_value=Response(data)) as mocked:
            self.assertEqual(chat("gemini","m",[{"role":"user","content":"x"}],
                                   stream=True,api_key_value="k"),"ok")
            self.assertIn("alt=sse",mocked.call_args.args[0].full_url)
    def test_openai_stream_done(self):
        data=b'data: {"choices":[{"delta":{"content":"ok"}}]}\n\ndata: [DONE]\n'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(chat("openai","m",[{"role":"user","content":"x"}],
                                   stream=True,api_key_value="k"),"ok")
    def test_openai_models_mock(self):
        data=b'{"data":[{"id":"m1"},{"id":"m2"}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(list_models("openai",api_key_value="k"),["m1","m2"])
    def test_anthropic_models_mock(self):
        data=b'{"data":[{"id":"claude-m"}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(list_models("anthropic",api_key_value="k"),["claude-m"])
    def test_gemini_models_mock(self):
        data=b'{"models":[{"name":"models/gemini-m"}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(list_models("gemini",api_key_value="k"),["gemini-m"])
    def test_ollama_models_mock(self):
        data=b'{"models":[{"name":"llama-m"}]}'
        with patch("urllib.request.urlopen",return_value=Response(data)):
            self.assertEqual(list_models("ollama"),["llama-m"])


if __name__=="__main__": unittest.main()
