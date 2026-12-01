"""Run the demo API manually with ``python -m qa_demo_api``."""

import argparse

from qa_demo_api.server import create_server


def main():
    parser = argparse.ArgumentParser(description="Run the local order demo API")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = create_server(host=args.host, port=args.port)
    print(f"Order API listening on http://{args.host}:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
