"""Download the project dataset from its public Zenodo record."""

from pathlib import Path
import ssl
from urllib.request import Request, urlopen


DATA_URL = "https://zenodo.org/records/15121027/files/steam-games.csv?download=1"
DEFAULT_DESTINATION = Path("data/steam-games.csv")


def download_data(destination=DEFAULT_DESTINATION):
    """Download the CSV and return the destination path."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = Request(DATA_URL, headers={"User-Agent": "SI507-Capstone/1.0"})
    certificate_paths = [
        Path("/etc/ssl/cert.pem"),
        Path("/etc/ssl/certs/ca-certificates.crt"),
    ]
    certificate_bundle = next((path for path in certificate_paths if path.exists()), None)
    context = ssl.create_default_context(
        cafile=str(certificate_bundle) if certificate_bundle else None
    )
    with urlopen(request, timeout=60, context=context) as response:
        content = response.read()
    if not content.startswith(b"title,genres,"):
        raise ValueError("The Zenodo response did not look like the expected CSV.")
    destination.write_bytes(content)
    return destination


if __name__ == "__main__":
    print(f"Downloaded dataset to {download_data()}")
