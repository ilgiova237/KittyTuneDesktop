# Chocolatey submission from the trip

The Chocolatey publisher account is registered and signed in. Chocolatey's
website no longer accepts nupkg uploads, so the tested uploader uses
`choco push` with an environment-scoped credential.

## Current status

The account and environment secret are configured. [Publication run 48170959420](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48170959420) completed successfully, including the push step. Do not submit the same version again. Moderation/public availability remains unconfirmed. The instructions below are retained for future credential setup.

## One-time secure setup

1. In the signed-in Chocolatey browser tab, open **account** and copy your API key.
2. In [the prepared GitHub environment](https://github.com/ilgiova237/KittyTuneDesktop237/settings/environments/30021406611/edit),
   add the environment secret named `CHOCOLATEY_API_KEY` and paste the key
   directly into GitHub's secret-value field. Do not paste it in chat or source.
3. This authorizes jobs using that environment on `master` to publish under
   your Chocolatey account. The environment is restricted to that branch.
   The current uploader submits only the checksum-pinned KittyTune 2.0.0 nupkg.

## Submit after setup

Open **Actions > Publish tested Chocolatey package > Run workflow** on
`master`. Enable **publish** to submit to Chocolatey moderation.
The default is false: a run with publication disabled verifies the artifact only.

The workflow downloads artifact `kittytune-chocolatey-2.0.0` from build
48103819511 and requires package SHA-256
`eba542c0917153f57a82fec6a75a8532588e5c65b2df87aea1b656e2486721ac`.
It does not check out or execute application/upstream code in the publishing job.
The GitHub token has only actions/content read permissions, and the Chocolatey
key is available only in the push step. The workflow never writes it to source
or uploads a log containing the credential.

[Verification run 48110233980](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48110233980)
passed; its publish job was intentionally skipped. No package has been
submitted by that verification run. Do not report the package live until
Chocolatey accepts and publishes it.

The source artifact has 30-day retention. After expiry, rebuild with the
packaging branch's **Prepare Chocolatey submission** workflow, inspect the
new package, and update the fixed run ID/hash before publishing. Rebuilt nupkg
ZIP metadata can change its hash even when the recipe is unchanged.
Do not rerun an already successful publication just to refresh this status.

Application downloads and all app metadata continue to use Alan's original
`alan7383/KittyTuneDesktop` repository. The fork workflow publishes recipes only.
