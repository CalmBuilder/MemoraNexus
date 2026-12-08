"""The model launcher selects its installed package and forwards server arguments."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from scripts import serve_decision_model


class ServeDecisionModelTests(unittest.TestCase):
    def test_serving_entry_point_receives_model_and_options(self) -> None:
        with TemporaryDirectory() as directory:
            model = Path(directory)
            (model / "serving").mkdir()
            (model / "serving" / "pyproject.toml").write_text('[project]\nname = "example-model-service"\n')
            received: list[str] = []
            entry = SimpleNamespace(
                name="example-model-service",
                group="console_scripts",
                load=lambda: lambda: received.extend(sys.argv),
            )
            package = SimpleNamespace(entry_points=[entry])
            argv = ["launcher", str(model), "--engine", "transformers", "--port", "18000"]
            with (
                patch.object(sys, "argv", argv),
                patch.object(serve_decision_model.metadata, "distribution", return_value=package) as resolve,
            ):
                serve_decision_model.main()
            resolve.assert_called_once_with("example-model-service")
            self.assertEqual(
                received[1:], ["serve", str(model.resolve()), "--engine", "transformers", "--port", "18000"]
            )

    def test_missing_serving_metadata_exits_with_an_error(self) -> None:
        with TemporaryDirectory() as directory, patch.object(sys, "argv", ["launcher", directory]):
            with self.assertRaises(SystemExit) as exc:
                serve_decision_model.main()
        self.assertEqual(exc.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
