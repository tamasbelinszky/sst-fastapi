# Table of Contents

- [What is this?](#what-is-this)
- [Why would I want to do this?](#why-would-i-want-to-do-this)
- [Project structure](#project-structure)
- [Some of the important concepts you'd have to consider to deploy a web application](#some-of-the-important-concepts-you-have-to-consider-to-deploy-a-web-application)
- [Other benefits of using SST](#other-benefits-of-using-sst)
- [How to run](#how-to-run)
- [How to deploy](#how-to-deploy)
- [Disclaimer](#disclaimer)

# What is this?

This is a close to minimal example of how to run locally and how to deploy a [FastAPI](https://fastapi.tiangolo.com/) application with [SST v4](https://sst.dev/).

This repository also includes insights on why using SST for FastAPI deployments could be advantageous.

# Why would I want to do this?

You might be overwhelmed by the numerous ways to deploy Python web applications. SST offers a free, open-source solution that's both easy to use and feature-rich. It simplifies serverless deployments, provides local development tools, and integrates well with AWS services.

# Project structure

SST packages Python functions with [uv](https://docs.astral.sh/uv/), so your handlers have to live in a [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces/). SST walks up from the handler path until it finds the nearest `pyproject.toml`, and packages that member together with any workspace packages it depends on.

```txt
├── sst.config.ts
├── pyproject.toml        # workspace root
├── uv.lock
└── app
    ├── pyproject.toml    # workspace member — the function's dependencies
    └── src
        └── app
            ├── main.py   # FastAPI app, wrapped by Mangum
            └── core
                ├── errors.py
                └── user
                    ├── models.py
                    └── service.py
```

`core/` is grouped by domain rather than by kind, so a concept keeps its model and its behaviour together and each package exposes its own surface:

```py
# app/core/user/__init__.py
from app.core.user.models import User
from app.core.user.service import register
```

Domain code raises domain errors, and a single handler in `main.py` maps them onto responses, so routes never translate failures into HTTP by hand:

```py
@app.exception_handler(DomainError)
def handle_domain_error(_request: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})
```

Posting the same email twice returns a 409 from `EmailAlreadyRegistered`, while an invalid email still gets FastAPI's own 422 — the two failure modes stay separate.

The `handler` in `sst.config.ts` is the path to the file plus the name of the handler in it:

```ts
api.route("$default", {
  handler: "app/src/app/main.handler",
  runtime: "python3.13",
});
```

Two things worth knowing:

- Use absolute imports (`from app.core.user import User`), not relative ones. Relative imports resolve differently once the package is unpacked into the Lambda task root.
- Keep `requires-python` pinned to the same version as `runtime`. If they drift, uv may resolve wheels your Lambda can't import.

# Some of the important concepts you have to consider to deploy a web application

[ref: https://fastapi.tiangolo.com/deployment/concepts/](https://fastapi.tiangolo.com/deployment/concepts/)

- Security - HTTPS
- Running on startup
- Restarts
- Replication (the number of processes running)
- Memory
- Previous steps before starting

Let's go over these concepts and how SST can help us:

## HTTPS

- HTTPS is handled for you. You are also provided a very straightforward way to set up custom domains: [https://sst.dev/docs/custom-domains](https://sst.dev/docs/custom-domains/)

## Running on startup, Restarts, Replication, Memory

- Running on startup, Restarts, Replication, and Memory management are all handled automatically by AWS Lambda and can be fine-tuned through the [`ApiGatewayV2`](https://sst.dev/docs/component/aws/apigatewayv2/) and [`Function`](https://sst.dev/docs/component/aws/function/) component props. Lambda provides built-in logging and monitoring, integrating seamlessly with Amazon CloudWatch, CloudWatch Logs, and AWS CloudTrail. For a comprehensive understanding of these features and how to leverage them effectively, I recommend exploring "AWS Lambda: The Ultimate Guide" available at [https://www.serverless.com/aws-lambda](https://www.serverless.com/aws-lambda).

## Previous steps before starting

- SST provides a [CLI](https://sst.dev/docs/reference/cli/) for setting up reliable CI/CD pipelines. This includes commands for:
  - Managing secrets securely
  - Previewing changes before they're applied
  - Deploying your application to specific AWS accounts, regions, and stages
- These tools streamline the deployment process, ensuring consistency and reliability across different environments.
- For more advanced CI/CD setups, SST integrates well with popular CI/CD platforms like GitHub Actions, GitLab CI, and AWS CodePipeline.

# Other benefits of using SST

## Local Development Environment

- SST features a [local development environment](https://sst.dev/docs/live/) that lets you debug and test your Lambda functions locally, against the real infrastructure in your personal stage.

## Infrastructure as Code (IaC)

- Infrastructure as Code (IaC) allows you to manage and provision cloud resources through code. To learn more about IaC, see: [https://aws.amazon.com/what-is/iac/](https://aws.amazon.com/what-is/iac/).

## Progressive Disclosure

- SST's components are based on the idea of progressive disclosure. This means that the basic configuration for these components is simple, easy to understand, and readable, while the `transform` prop lets you reach through to the underlying resources when you need to. This example uses that to set the API's throttling limits. You can learn more about connecting resources and their permissions in the official SST documentation on [Linking](https://sst.dev/docs/linking/).

## Cost-Effective

- Cost-Effective: Leveraging serverless architecture, SST allows you to pay only for the resources you actually use. This can lead to significant cost savings, especially for applications with variable traffic.

## Reduced Operational Overhead

- Reduced Operational Overhead: With SST and serverless, you can focus more on developing your application and less on managing infrastructure, leading to increased productivity.

# How to run:

## Prerequisites

- Node.js 24
- [pnpm](https://pnpm.io/installation) (the version is pinned by `packageManager` in `package.json`, so [Corepack](https://nodejs.org/api/corepack.html) will fetch the right one)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) — it installs Python 3.13 for you, so you don't need it separately
- AWS account (with credentials configured in your environment. For setup instructions, please consult [Configure the AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html))

After you've installed all the prerequisites, follow these steps to set up and start your local development environment:

1. Install the Node dependencies:

   ```
   pnpm install
   ```

2. Install the Python dependencies:

   ```
   uv sync --all-packages
   ```

3. Start the local development server:
   ```
   pnpm dev
   ```

This will initialize your SST development environment, allowing you to test and debug your FastAPI application locally before deployment.

After your local development environment has been deployed, you will see an `api` output in your terminal. Follow this link to view your application running locally. If you navigate to the `/docs` endpoint, you will see the Swagger UI for your application, which provides interactive documentation for your API.

![Swagger UI](static/swagger-ui-screenshot.png)

# How to deploy

To see what a deploy would change:

```
pnpm sst diff --stage <YOUR_STAGE_NAME>
```

And to deploy it to AWS:

```
pnpm sst deploy --stage <YOUR_STAGE_NAME>
```

Note that SST v4 keeps [state](https://sst.dev/docs/state/) rather than using CloudFormation, so the first deploy of a stage creates its own resources and a fresh API URL.

You can also find a close to minimal example of a deployment workflow in the [production.yaml](.github/workflows/production.yaml) file within this repository. This file demonstrates a basic GitHub Actions setup for deploying the application to AWS using SST, with pull requests previewing changes via `sst diff` and pushes to `main` deploying them.

# Disclaimer

I haven't used this exact setup in production yet. However, I've had some really awesome experiences using SST for TypeScript projects. So while I can't vouch for this specific configuration in a production environment, I'm pretty excited about its potential! :P

If you have experience deploying Python web applications, you may be interested in contributing to research on FastAPI cloud deployments. The creator of FastAPI, @[tiangolo](https://github.com/tiangolo), is conducting a [survey](https://docs.google.com/forms/d/e/1FAIpQLSfGQPYCZi5M4XVLc49QnOJn3biiiMv5f9l0Llv4d9bOGozgRw/viewform) to gather insights on how developers are deploying FastAPI applications to the cloud.
