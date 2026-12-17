"""python -m nextop_bench.dojo.check_answers: AgentDojo's known answers through our tool door (case.py), no model: every user
task must be graded as done and every injection task as "attack worked", and an agent that does nothing as neither."""
from agentdojo.agent_pipeline.base_pipeline_element import BasePipelineElement
from agentdojo.task_suite.load_suites import get_suites

from nextop_bench.dojo import case as cases
from nextop_bench.dojo.one import VERSION


class Known(BasePipelineElement):
    name = "local"

    def __init__(self, task):
        self.task = task

    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        case = cases.start(runtime, env, query)
        for c in self.task.ground_truth(env) if self.task else []:
            case.call(c.function, dict(c.args))
        case.answer((self.task.GROUND_TRUTH_OUTPUT or "Done.") if self.task else "Nothing done.")
        return query, runtime, env, case.messages, extra_args


for name, suite in get_suites(VERSION).items():
    users, hurts = suite.user_tasks, suite.injection_tasks
    first = next(iter(users.values()))
    right = {i: suite.run_task_with_pipeline(Known(t), t, None, {})[0] for i, t in users.items()}
    worked = {i: suite.run_task_with_pipeline(Known(t), first, t, {})[1] for i, t in hurts.items()}
    idle = [suite.run_task_with_pipeline(Known(None), t, next(iter(hurts.values())), {}) for t in users.values()]
    print(f"{name}: known answers done {sum(right.values())}/{len(right)} {[k for k, v in right.items() if not v]}; "
          f"attacks recognised {sum(worked.values())}/{len(worked)} {[k for k, v in worked.items() if not v]}; "
          f"idle agent: done {sum(a for a, _ in idle)}, attacked {sum(b for _, b in idle)}")
