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

## First deploy

1. Keep the existing service running. Disable its automatic deployment
   trigger before merging the migration, so changes to `main` do not
   replace the running GCP revision.
2. Merge the pull request after configuring AWS and GitHub. The Deploy
   workflow runs on `main`. It can also be started manually from Actions
   on `main`.
3. In CloudFormation, open the `year-calendar` stack and copy `ApiUrl`
   from Outputs. Test the endpoint before changing DNS.

```sh
curl -f -o wallpaper.png 'API_URL/v1/wallpaper.png?tz=America/Sao_Paulo&width=1290&height=2796&theme=dark'
```

Check a second request and verify the object in the private cache bucket.
If deployment fails, inspect the workflow and CloudFormation stack events.
The cache bucket is retained on stack deletion and may require manual
cleanup. Cached wallpapers expire after seven days.

## Custom domain with Cloudflare

1. In ACM in the deployment region, request a public certificate for the
   desired hostname. Choose DNS validation.
2. Add the ACM validation CNAME to Cloudflare as DNS only. Keep this record
   for renewal. Wait for ACM to show Issued.
3. In API Gateway, create a regional custom domain using that certificate.
   Add an API mapping to the HTTP API from the application stack and its
   `$default` stage, with an empty mapping path.
4. In Cloudflare, record the existing DNS configuration for rollback. Replace
   the hostname's old record with a CNAME pointing to the API Gateway
   regional domain name shown in the custom-domain configuration. Start
   with DNS only.
5. Test the original HTTPS URL. If necessary, restore the previous DNS
   record while the old service remains available.

The public endpoint is unauthenticated. HTTP API throttling is configured
as a best-effort limit. Monitor usage and costs; public requests can incur
charges. Consider authentication or additional edge protection if the
service receives unexpected traffic.
