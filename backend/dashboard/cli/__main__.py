from cleo.application import Application

from backend.dashboard.cli.dump_openapi import DumpOpenApiCommand


def create_application() -> Application:
    application = Application("Dashboard CLI")
    application.add(DumpOpenApiCommand())
    return application


if __name__ == "__main__":
    raise SystemExit(create_application().run())
