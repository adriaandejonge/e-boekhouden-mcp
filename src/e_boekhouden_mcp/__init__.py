from .server import mcp


def main() -> None:
    from dotenv import load_dotenv
    load_dotenv()
    mcp.run()


__all__ = ["main"]
