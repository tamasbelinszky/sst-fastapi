/// <reference path="./.sst/platform/config.d.ts" />

export default $config({
  app(input) {
    return {
      name: "sst-fastapi",
      home: "aws",
      providers: { aws: { region: "eu-central-1" } },
      removal: input?.stage === "production" ? "retain" : "remove",
      protect: input?.stage === "production",
    };
  },
  async run() {
    const api = new sst.aws.ApiGatewayV2("Api", {
      transform: {
        stage: {
          defaultRouteSettings: {
            throttlingRateLimit: 10,
            throttlingBurstLimit: 10,
          },
        },
      },
    });

    // `$default` catches every method and path, including `/`, and hands the
    // request to Mangum, which adapts it to FastAPI's ASGI interface.
    api.route("$default", {
      handler: "app/src/app/main.handler",
      runtime: "python3.13",
    });

    return { api: api.url };
  },
});
