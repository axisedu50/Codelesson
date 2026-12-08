from codelesson.pipeline.base import Stage
from codelesson.pipeline.batch import BatchStage
from codelesson.pipeline.runner import Pipeline, PipelineHooks


class SeedStage(Stage):
    def post(self, shared, prep_res, exec_res):
        shared["items"] = [1, 2, 3]
        return "process"


class SquareBatchStage(BatchStage):
    def prep(self, shared):
        return shared["items"]

    def exec(self, item):
        if item == 2 and self.cur_retry == 0:
            raise ValueError("retry once")
        return item * item

    def post(self, shared, prep_res, exec_res):
        shared["results"] = exec_res
        return "done"


def test_batch_stage_and_hooks():
    events = []
    hooks = PipelineHooks(
        on_stage_start=lambda st: events.append(("start", type(st).__name__)),
        on_stage_end=lambda st, act: events.append(("end", type(st).__name__, act)),
        on_stage_retry=lambda st, att, exc: events.append(("retry", att)),
    )
    seed = SeedStage()
    batch = SquareBatchStage(max_retries=2, wait=0)
    seed.next(batch, "process")

    shared = {}
    last_action = Pipeline(start=seed, hooks=hooks).run(shared)
    assert last_action == "done"
    assert shared["results"] == [1, 4, 9]
    assert events == [
        ("start", "SeedStage"),
        ("end", "SeedStage", "process"),
        ("start", "SquareBatchStage"),
        ("retry", 1),
        ("end", "SquareBatchStage", "done"),
    ]
