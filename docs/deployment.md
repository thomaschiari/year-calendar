# Deployment setup

## One-time AWS setup

1. Choose an AWS region and use it for every step. Set a billing budget and
   alerts in Billing before deploying. Budget alerts do not cap spending.
2. In IAM, add an OpenID Connect provider with URL
   `https://token.actions.githubusercontent.com` and audience
   `sts.amazonaws.com`. Reuse the provider if it already exists in the account.
3. In CloudFormation, create a stack named `year-calendar-bootstrap` using
   `infra/bootstrap.yaml` from this branch. Set `GitHubProviderArn` to the
   provider ARN and `GitHubSubject` to the exact subject for this repository's
   main branch. A legacy default subject has the form
   `repo:OWNER/REPO:ref:refs/heads/main`. An immutable default subject has the
   form `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:refs/heads/main`. Check the
   repository's OIDC settings if it uses a customized subject. Do not use a
   wildcard. A repository rename or transfer can require updating the subject.
4. Acknowledge the named IAM resources and create the stack. Its Outputs
   contain the deploy role ARN, CloudFormation role ARN and artifact bucket.
   The bootstrap creates fixed IAM role names, so use one installation per
   AWS account unless you adapt the names and policies.

The deployment role can operate the application stack and pass the
CloudFormation role. The latter can manage the application's resources,
including API Gateway resources in the selected region. Review the policies
in `infra/bootstrap.yaml` before deploying.

## GitHub settings

Under Settings → Secrets and variables → Actions, add these repository
variables using the bootstrap outputs.

| Variable | Value |
| --- | --- |
| `AWS_REGION` | Chosen region |
| `AWS_DEPLOY_ROLE_ARN` | `DeployRoleArn` |
| `AWS_CFN_ROLE_ARN` | `CloudFormationRoleArn` |
| `AWS_ARTIFACT_BUCKET` | `ArtifactBucket` |

Add the repository Actions secret `QUOTES_URL` with the URL of the quotes
API used by the existing deployment. The response must contain a JSON array
of objects with `q` and `a` fields. No AWS access keys are required.

Protect `main` with review and required tests. Do not grant deployment
credentials to pull-request workflows. Review Git history and rotate any
previously committed credentials before making the repository public.

## Cloudflare and origin protection

Before merging the origin-protection change, configure the custom domain
and Cloudflare. This deployment disables the default execute-api endpoint
and requires the verification header on every Lambda invocation.

1. In ACM in the API's region, request a certificate for the custom hostname.
   Add the ACM validation CNAME in Cloudflare as DNS only and keep it for
   renewal. Wait for Issued.
2. In API Gateway, create a regional custom domain with that certificate.
   Map the HTTP API to the `$default` stage with an empty mapping path.
3. In Cloudflare, point the hostname's CNAME to the regional domain name
   shown by API Gateway. Enable Proxied and use Full (strict) TLS.
4. Generate a secret with `openssl rand -hex 32`. Store the 64-character
   lowercase hexadecimal value as the GitHub Actions repository secret
   `ORIGIN_VERIFY_SECRET`.
5. In Cloudflare Rules → Transform Rules → Modify Request Header, create a
   rule matching the custom hostname. Use Set static to set
   `X-Origin-Verify` to the same secret. Overwrite any incoming value.
   Keep the value out of source control and logs.
6. Merge and deploy. Test the custom URL and verify that the default
   execute-api URL returns 403. The origin must reject requests without the
   correct header. Keep a rollback plan if the Cloudflare rule is misconfigured.

The secret is available to principals allowed to read the Lambda
configuration. Restrict access to Cloudflare rules and AWS configuration.
Rotate by coordinating the Cloudflare rule and the deployed secret.
The verification runs inside Lambda, so rejected origin requests can still
incur API Gateway and Lambda charges. Monitor usage and billing.

For the initial deployment, configure the custom domain before enabling
origin verification and disabling execute-api. A fresh installation can
first deploy the infrastructure with those settings temporarily omitted,
configure the domain, then deploy the protected configuration.

