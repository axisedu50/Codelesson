from codelesson.pipeline.base import Stage


class AddStage(Stage):
    def __init__(self, delta: int) -> None:
        super().__init__()
        self.delta = delta

    def prep(self, shared):
        return shared.get("value", 0)

    def exec(self, prep_res):
        return prep_res + self.delta

    def post(self, shared, prep_res, exec_res):
        shared["value"] = exec_res
        return "next"


def test_stage_run_and_chaining():
    s1 = AddStage(2)
    s2 = AddStage(5)
    returned = s1 >> s2
    assert returned is s2
    assert s1.successors["default"] is s2

    shared = {"value": 10}
    action = s1.run(shared)
    assert action == "next"
    assert shared["value"] == 12
