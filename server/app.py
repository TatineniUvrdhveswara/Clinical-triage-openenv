from openenv.core.env_server.http_server import create_fastapi_app

from models import TriageAction, TriageObservation
from .environment import ClinicalTriageEnvironment
import uvicorn

import logging
logging.getLogger("uvicorn.access").setLevel(logging.ERROR)

app = create_fastapi_app(
    ClinicalTriageEnvironment,
    TriageAction,
    TriageObservation,
)


def main() -> None:
    uvicorn.run("server.app:app", host="0.0.0.0", port=7860)


if __name__ == "__main__":
    main()