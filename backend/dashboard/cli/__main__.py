from pathlib import Path

import yaml
from cleo.application import Application
from cleo.commands.command import Command

from backend.dashboard.app import app


class DumpOpenApiCommand(Command):
    name = "dump-openapi"
    description = "Dump the application's OpenAPI specification to out/openapi.yaml."

    def handle(self) -> int:
        output_path = Path("out/openapi.yaml")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            yaml.safe_dump(app.openapi(), allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )
        self.line(f"<info>OpenAPI specification written to {output_path}</info>")
        return 0


def create_application() -> Application:
    application = Application("Dashboard CLI")
    application.add(DumpOpenApiCommand())
    return application


if __name__ == "__main__":
    raise SystemExit(create_application().run())
