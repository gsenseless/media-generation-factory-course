# Homework 1: Illustrated City Postcards

[Back to the course README](../README.md)

Generate illustrated postcards for a list of cities using a remote Nebius Sana Endpoint.
The script runs locally and calls the Endpoint; no local GPU is needed.

## Setup

Requirements: Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

From the repository root, install the dependencies and create your local environment file:

```bash
uv sync
cp .env.example .env
```

Deploy the ready-made [Sana Endpoint](https://github.com/nebius/serverless-ai-cookbook/tree/main/templates/endpoint-sana) on one preemptible L40S using the [Nebius deployment link](https://console.nebius.com/serverless/endpoint/create?image=cr.eu-north1.nebius.cloud%2Fe00gw2b7v3pxetvpy7%2Fsana-serve%3A660347b&targetPort=8000&platform=gpu-l40s-a&preset=1gpu-8vcpu-32gb&diskSize=500GiB&preemptible=true&auth=true). Once it is ready, copy its public endpoint URL and generated bearer token into `.env`:

```dotenv
BASE_URL=https://your-endpoint-url
TOKEN=your-endpoint-token
```

Keep `.env` private; it is excluded from Git. Never commit or share the endpoint token. The Endpoint may take time to become ready while its model weights load.

## Generate postcards

Provide a UTF-8 text file with one nonblank city per line. For example, use the included sample:

```bash
uv run python HW1/postcards.py generate --cities HW1/cities.example.txt
```

The script sends one request at a time. Each run saves its PNGs, `measurements.csv`, and `run.json` under `HW1/runs/`.

To estimate generation GPU cost, use the expected average request duration and the current hourly price shown for your Endpoint:

```bash
uv run python HW1/postcards.py estimate \
  --n-cities 1000 \
  --seconds-per-image 60 \
  --hourly-rate-usd 1.00 \
  --startup-minutes 5
```

`--n-cities` defaults to 1000. The estimate includes the specified startup time and image-generation time only. It excludes idle time and is not a billing quote; preemptible capacity can be interrupted, and prices may change. Measured request durations are recorded for each run.

**Important:** finishing or failing the script does not stop or delete the Endpoint. Stop/delete it in Nebius when finished to prevent further charges, and check **Billing → Usage** afterward. Follow [Nebius Endpoint cleanup guidance](https://docs.nebius.com/serverless/endpoints/manage#how-to-delete-an-endpoint).

[Back to the course README](../README.md)
