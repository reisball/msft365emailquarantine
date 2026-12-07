# MS Defender Quarantine Manager

Publisher: Kai Seidenschnur <br>
Connector Version: 1.1.2 <br>
Product Vendor: Microsoft <br>
Product Name: Exchange Online Quarantine <br>
Minimum Product Version: 8.7.0

Ingest Microsoft Defender quarantine emails through Azure Automation into native SOAR or ES workflows. Inspect, release or deny quarantine messages.

When a recipient requests release of a quarantined email, this app imports the message into Splunk SOAR for investigation. The original email and its attachments are available in the Vault. Importing a message does not release it.

## Configure the asset

Use Splunk SOAR 8.7 or later with Python 3.13. Publish the [Azure Automation runbook](https://github.com/reisball/ms-defender-quarantine-manager/blob/v1.1.2/docs/installation.md#5-publish-the-runbook-and-configure-the-start-method) before configuring a new asset. For new installations, use the [companion runbook from the v1.1.2 source release](https://github.com/reisball/ms-defender-quarantine-manager/releases/tag/v1.1.2). Existing assets can keep runbook 1.1.1 with either start method, or 1.1.0 with Webhook. SOAR event and linked ES ingestion both support Automation Broker polling. Do not move an asset with import history between native and broker polling. See the [support matrix](https://github.com/reisball/ms-defender-quarantine-manager/blob/v1.1.2/docs/compatibility.md).

The Automation Account’s **managed identity** connects to Exchange Online and needs [quarantine permissions](https://github.com/reisball/ms-defender-quarantine-manager/blob/v1.1.2/docs/installation.md#2-grant-exchange-permissions). The separate **Entra app registration** configured below only [reads Azure job status and output](https://github.com/reisball/ms-defender-quarantine-manager/blob/v1.1.2/docs/installation.md#3-create-an-azure-job-reader-role). For REST start, the registration also needs job write permission.

### Runbook start method

Set **Runbook start method** to `webhook` (default) or `rest`, then fill in the matching field:

### Required fields for both methods

| Asset field | What to enter |
|---|---|
| Subscription ID (Azure Automation Account) | Find the subscription listed on the Automation Account’s Overview page. Open that subscription and copy its ID (a GUID), not its display name. |
| Resource Group Name (Azure Automation Account) | Copy the resource group name shown on the Automation Account’s Overview page. Use the name, not the full resource ID. |
| Account Name (Azure Automation Account) | Copy the name of the Automation Account resource, not the name of the runbook inside it. |
| Directory / Tenant ID (Entra App registration) | Open the job-reader app in Microsoft Entra **App registrations** and copy **Directory (tenant) ID** from **Overview**. Use the GUID, not a domain name. [Register an app](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app). |
| Application / Client ID (Entra App registration) | From the same app’s **Overview**, copy **Application (client) ID**, not **Object ID**. |
| Client Secret Value (Entra App registration) | In that same app registration, open **Certificates & secrets** and copy the new secret’s **Value**, not its **Secret ID**. [Add a client secret](https://learn.microsoft.com/en-us/entra/identity-platform/how-to-add-credentials?tabs=client-secret). |

### Configuration Settings

| Asset field | What it controls |
|---|---|
| HTTPS webhook URL (only needed when Webhook is selected) | Paste the complete HTTPS URL, including the token, for the webhook attached to the published runbook. [Create a webhook](https://learn.microsoft.com/en-us/azure/automation/automation-webhooks). |
| Published runbook name (only needed when Azure REST API is selected) | Enter the exact name of the published runbook in the Automation Account, not the PowerShell filename. |
| Connection: Exchange domain (blank = variable) | Enter the Exchange tenant domain (for example, `contoso.onmicrosoft.com`), or leave it blank if the Automation Account has an `ExchangeOrganization` variable. One is required. |
| Email import: Maximum active messages (1-50; default 10) | Maximum unresolved messages tracked at once, not a limit on messages per poll. |
| Email import: Completed-entry retention (whole days, 1-365) | Keeps completed tracking entries for 30 days by default. A message can be imported again if it reappears after its entry expires. |
| Mail fields: Group selected fields: combined or separate | Use `combined` (default) for one email artifact per event, or `separate` for individual artifacts. |
| Mail fields: From, To, Subject, email date, Message-ID | Included by default. Turn off any fields your workflow does not need. |
| Mail fields: Cc, Reply-To, received date, quarantine identity | Off by default. Enable them if a playbook or analyst needs those fields in the email artifacts. |
| Advanced: Job status check (whole seconds, 1-60; default 5) | Time between status checks for an Azure job. This does not change the SOAR import schedule. |
| Advanced: Job timeout (whole seconds, 600-3600; default 600) | How long the app waits for an Azure job; reaching this limit does not cancel the job. |

## Verify the first import

1. Save the asset and run **Test Connectivity**. It checks Azure job access and reads the quarantine list; it does not release mail.
1. In **Ingest Settings**, choose a SOAR container label and leave the schedule off. Use one ingesting asset per tenant.
1. With a known release request in Microsoft Defender, click **Poll Now**. Check that the SOAR event contains the original EML, its attachments in the Vault, and the selected email fields. If there are no pending release requests, no event is expected.
1. Set the schedule once the manual import works. For findings instead of SOAR events, see the separate [Enterprise Security setup](https://github.com/reisball/ms-defender-quarantine-manager/blob/v1.1.2/docs/ingestion.md#enterprise-security).

## Support

For questions or bug reports, use the [project issue tracker](https://github.com/reisball/ms-defender-quarantine-manager/issues).

### Configuration variables

This table lists the configuration variables required to operate MS Defender Quarantine Manager. These variables are specified when configuring a Exchange Online Quarantine asset in Splunk SOAR.

VARIABLE | REQUIRED | TYPE | DESCRIPTION
-------- | -------- | ---- | -----------
**runbook_start_method** | optional | string | Runbook start method |
**webhook_url** | optional | password | HTTPS webhook URL (only needed when Webhook is selected) |
**runbook_name** | optional | string | Published runbook name (only needed when Azure REST API is selected) |
**azure_subscription_id** | required | string | Subscription ID (Azure Automation Account) |
**azure_resource_group** | required | string | Resource Group Name (Azure Automation Account) |
**azure_automation_account** | required | string | Account Name (Azure Automation Account) |
**azure_tenant_id** | required | string | Directory / Tenant ID (Entra App registration) |
**azure_client_id** | required | string | Application / Client ID (Entra App registration) |
**azure_client_secret** | required | password | Client Secret Value (Entra App registration) |
**exchange_organization** | optional | string | Connection: Exchange domain (blank = variable) |
**on_poll_max_containers** | optional | numeric | Email import: Maximum active messages (1-50; default 10) |
**worker_terminal_retention_days** | optional | numeric | Email import: Completed-entry retention (whole days, 1-365) |
**artifact_layout** | optional | string | Mail fields: Group selected fields: combined or separate |
**artifact_field_from** | optional | boolean | Mail fields: From |
**artifact_field_to** | optional | boolean | Mail fields: To |
**artifact_field_cc** | optional | boolean | Mail fields: Cc |
**artifact_field_reply_to** | optional | boolean | Mail fields: Reply-To |
**artifact_field_subject** | optional | boolean | Mail fields: Subject |
**artifact_field_email_date** | optional | boolean | Mail fields: email date |
**artifact_field_received_date** | optional | boolean | Mail fields: received date |
**artifact_field_message_id** | optional | boolean | Mail fields: Message-ID |
**artifact_field_quarantine_identity** | optional | boolean | Mail fields: quarantine identity |
**poll_interval_seconds** | optional | numeric | Advanced: Job status check (whole seconds, 1-60; default 5) |
**poll_timeout_seconds** | optional | numeric | Advanced: Job timeout (whole seconds, 600-3600; default 600) |

### Supported Actions

[test connectivity](#action-test-connectivity) - Verify Azure authentication, webhook, job polling and protected Exchange list output. <br>
[on poll](#action-on-poll) - Import Requested messages into SOAR with acknowledged Vault uploads. <br>
[on es poll](#action-on-es-poll) - Import Requested messages as ES findings with a linked SOAR event. <br>
[deny quarantine release](#action-deny-quarantine-release) - Deny a user's request to release a quarantined message <br>
[release quarantine message](#action-release-quarantine-message) - Release a quarantined message to all original recipients <br>
[inspect release environment](#action-inspect-release-environment) - Read-only inspection of the runbook, Exchange cmdlets and one exact quarantine identity; tenant RBAC diagnostics require opt-in

## action: 'test connectivity'

Verify Azure authentication, webhook, job polling and protected Exchange list output.

Type: **test** <br>
Read only: **True**

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.summary.app_version | string | | |
action_result.summary.runbook_version | string | | |
action_result.summary.runbook_build_id | string | | |
action_result.summary.version_warning | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'on poll'

Import Requested messages into SOAR with acknowledged Vault uploads.

Type: **ingest** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**start_time** | optional | Start of time range, in epoch time (milliseconds). | numeric | |
**end_time** | optional | End of time range, in epoch time (milliseconds). | numeric | |
**container_count** | optional | Maximum number of container records to query for. | numeric | |
**artifact_count** | optional | Maximum number of artifact records to query for. | numeric | |
**container_id** | optional | Comma-separated list of container IDs to limit the ingestion to. | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.start_time | numeric | | |
action_result.parameter.end_time | numeric | | |
action_result.parameter.container_count | numeric | | |
action_result.parameter.artifact_count | numeric | | |
action_result.parameter.container_id | string | | |
action_result.summary.candidates | numeric | | |
action_result.summary.containers_created | numeric | | |
action_result.summary.messages_published | numeric | | |
action_result.summary.ingestion_enabled | boolean | | True False |
action_result.summary.active_messages | numeric | | |
action_result.summary.active_limit | numeric | | |
action_result.summary.ingest_target | string | | |
action_result.summary.requested_containers | numeric | | |
action_result.summary.terminal_observed | numeric | | |
action_result.summary.failed_imports | numeric | | |
action_result.summary.errors | numeric | | |
action_result.summary.candidate_window | numeric | | |
action_result.summary.results_may_be_truncated | boolean | | True False |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'on es poll'

Import Requested messages as ES findings with a linked SOAR event.

Type: **ingest** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**start_time** | optional | Start of time range, in epoch time (milliseconds). | numeric | |
**end_time** | optional | End of time range, in epoch time (milliseconds). | numeric | |
**container_count** | optional | Maximum number of findings to query for. | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.start_time | numeric | | |
action_result.parameter.end_time | numeric | | |
action_result.parameter.container_count | numeric | | |
action_result.summary.candidates | numeric | | |
action_result.summary.containers_created | numeric | | |
action_result.summary.messages_published | numeric | | |
action_result.summary.ingestion_enabled | boolean | | True False |
action_result.summary.active_messages | numeric | | |
action_result.summary.active_limit | numeric | | |
action_result.summary.ingest_target | string | | |
action_result.summary.requested_containers | numeric | | |
action_result.summary.terminal_observed | numeric | | |
action_result.summary.failed_imports | numeric | | |
action_result.summary.errors | numeric | | |
action_result.summary.candidate_window | numeric | | |
action_result.summary.results_may_be_truncated | boolean | | True False |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'deny quarantine release'

Deny a user's request to release a quarantined message

Type: **correct** <br>
Read only: **False**

Submits at most one job for an exact quarantine identity. Success requires Exchange to confirm Denied. A timeout does not cancel the job; inspect unknown or pending outcomes before attempting another disposition.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**identity** | required | Exact quarantine identity in GUID1\\GUID2 format. Use container:data.quarantine_identity from the SOAR event or linked ES finding container. | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.identity | string | | |
action_result.data.\*.status | string | | denied already_denied |
action_result.data.\*.message | string | | Quarantine deny confirmed by Exchange. |
action_result.data.\*.identity | string | | c14401cf-aa9a-465b-cfd5-08d0f0ca37c5\\4c2ca98e-94ea-db3a-7eb8-3b63657d4db7 |
action_result.data.\*.action | string | | deny |
action_result.data.\*.runbook_version | string | | 1.1.2 |
action_result.data.\*.azure_job_id | string | | aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee |
action_result.data.\*.last_job_status | string | | Running Stopped Completed |
action_result.data.\*.observed_release_status | string | | Denied PreparingToRelease |
action_result.data.\*.observed_identity | string | | c14401cf-aa9a-465b-cfd5-08d0f0ca37c5\\4c2ca98e-94ea-db3a-7eb8-3b63657d4db7 |
action_result.data.\*.outcome | string | | |
action_result.data.\*.error_code | string | | |
action_result.data.\*.error | boolean | | True False |
action_result.data.\*.runbook_build_id | string | | |
action_result.summary.status | string | | |
action_result.summary.outcome | string | | |
action_result.summary.azure_job_id | string | | |
action_result.summary.last_job_status | string | | |
action_result.summary.runbook_version | string | | |
action_result.summary.observed_release_status | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'release quarantine message'

Release a quarantined message to all original recipients

Type: **correct** <br>
Read only: **False**

Submits at most one job for an exact quarantine identity. Success requires Exchange to confirm Released. A timeout does not cancel the job; inspect unknown or pending outcomes before attempting another disposition.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**identity** | required | Exact quarantine identity in GUID1\\GUID2 format. Use container:data.quarantine_identity from the SOAR event or linked ES finding container. | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.identity | string | | |
action_result.data.\*.status | string | | released already_released |
action_result.data.\*.message | string | | Quarantine release confirmed by Exchange. |
action_result.data.\*.identity | string | | c14401cf-aa9a-465b-cfd5-08d0f0ca37c5\\4c2ca98e-94ea-db3a-7eb8-3b63657d4db7 |
action_result.data.\*.action | string | | release |
action_result.data.\*.runbook_version | string | | 1.1.2 |
action_result.data.\*.azure_job_id | string | | aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee |
action_result.data.\*.last_job_status | string | | Running Stopped Completed |
action_result.data.\*.observed_release_status | string | | Released PreparingToRelease |
action_result.data.\*.observed_identity | string | | c14401cf-aa9a-465b-cfd5-08d0f0ca37c5\\4c2ca98e-94ea-db3a-7eb8-3b63657d4db7 |
action_result.data.\*.outcome | string | | |
action_result.data.\*.error_code | string | | |
action_result.data.\*.error | boolean | | True False |
action_result.data.\*.runbook_build_id | string | | |
action_result.summary.status | string | | |
action_result.summary.outcome | string | | |
action_result.summary.azure_job_id | string | | |
action_result.summary.last_job_status | string | | |
action_result.summary.runbook_version | string | | |
action_result.summary.observed_release_status | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'inspect release environment'

Read-only inspection of the runbook, Exchange cmdlets and one exact quarantine identity; tenant RBAC diagnostics require opt-in

Type: **investigate** <br>
Read only: **True**

Checks the exact quarantine identity without releasing or denying it. Set include_rbac=true to also inspect tenant role contracts and relevant role-group membership.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**identity** | required | Exact quarantine Identity in GUID1\\GUID2 form. The diagnose action reads this identity but never releases or denies it. | string | |
**include_rbac** | optional | Explicitly opt in to tenant-wide read-only RBAC and role-group diagnostics after the exact quarantine identity has been bound. Defaults to false. | boolean | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.identity | string | | |
action_result.parameter.include_rbac | boolean | | |
action_result.data.\*.action | string | | |
action_result.data.\*.identity | string | | |
action_result.data.\*.status | string | | |
action_result.data.\*.inspected_at_utc | string | | |
action_result.data.\*.result_count | numeric | | |
action_result.data.\*.observed_identity | string | | |
action_result.data.\*.observed_release_status | string | | |
action_result.data.\*.inspection_error | string | | |
action_result.data.\*.handling | string | | |
action_result.data.\*.error_code | string | | |
action_result.data.\*.runbook_version | string | | |
action_result.data.\*.runbook_source_revision | string | | |
action_result.data.\*.runbook_build_id | string | | |
action_result.data.\*.powershell_version | string | | |
action_result.data.\*.powershell_edition | string | | |
action_result.data.\*.powershell_platform | string | | |
action_result.data.\*.powershell_os | string | | |
action_result.data.\*.exchange_auth_method | string | | |
action_result.data.\*.exchange_online_management_version | string | | |
action_result.data.\*.exchange_online_management_path | string | | |
action_result.data.\*.cmdlet_name | string | | |
action_result.data.\*.cmdlet_command_type | string | | |
action_result.data.\*.cmdlet_module_name | string | | |
action_result.data.\*.cmdlet_module_version | string | | |
action_result.data.\*.cmdlet_default_parameter_set | string | | |
action_result.data.\*.cmdlet_parameter_sets | string | | |
action_result.data.\*.cmdlet_metadata_error | string | | |
action_result.data.\*.exchange_auth_method_source | string | | |
action_result.data.\*.exchange_organization | string | | |
action_result.data.\*.exchange_organization_source | string | | |
action_result.data.\*.exchange_connection_metadata | string | | |
action_result.data.\*.exchange_connection_metadata_error | string | | |
action_result.data.\*.cmdlet_contract_id | string | | |
action_result.data.\*.cmdlet_expected_argument_names | string | | |
action_result.data.\*.cmdlet_parameter_names | string | | |
action_result.data.\*.permission_queries_read_only | boolean | | True False |
action_result.data.\*.include_rbac | boolean | | True False |
action_result.data.\*.rbac_included | boolean | | True False |
action_result.data.\*.rbac_diagnostics_status | string | | complete partial not_evaluated not_requested |
action_result.data.\*.rbac_diagnostics_reason | string | | |
action_result.data.\*.rbac_empty_contracts.\* | string | | |
action_result.data.\*.rbac_required_cmdlets.\* | string | | |
action_result.data.\*.rbac_available_cmdlets.\* | string | | |
action_result.data.\*.missing_cmdlets.\* | string | | |
action_result.data.\*.missing_cmdlet_count | numeric | | |
action_result.data.\*.read_roles | string | | |
action_result.data.\*.export_roles | string | | |
action_result.data.\*.release_to_all_roles | string | | |
action_result.data.\*.release_deny_roles | string | | |
action_result.data.\*.quarantine_role_present | boolean | | True False |
action_result.data.\*.quarantine_role_groups | string | | |
action_result.data.\*.matched_quarantine_role_groups | string | | |
action_result.data.\*.managed_identity_claims_status | string | | |
action_result.data.\*.managed_identity_app_id | string | | |
action_result.data.\*.managed_identity_object_id | string | | |
action_result.data.\*.service_principal_registered | boolean | | True False |
action_result.data.\*.registered_service_principal_identity | string | | |
action_result.data.\*.registered_service_principal_app_id | string | | |
action_result.data.\*.registered_service_principal_object_id | string | | |
action_result.data.\*.role_group_membership_evaluated | boolean | | True False |
action_result.data.\*.quarantine_group_membership_confirmed | boolean | | True False |
action_result.data.\*.quarantine_administrator_membership_confirmed | boolean | | True False |
action_result.data.\*.role_assignment_matches_identity | boolean | | True False |
action_result.data.\*.quarantine_role_group_total_count | numeric | | |
action_result.data.\*.quarantine_role_group_inspected_count | numeric | | |
action_result.data.\*.quarantine_role_group_inspection_truncated | boolean | | True False |
action_result.data.\*.permission_query_error_count | numeric | | |
action_result.data.\*.permission_query_error_retained_count | numeric | | |
action_result.data.\*.permission_query_error_dropped_count | numeric | | |
action_result.data.\*.permission_query_errors_truncated | boolean | | True False |
action_result.data.\*.permission_query_errors.\*.query | string | | |
action_result.data.\*.permission_query_errors.\*.cmdlet | string | | |
action_result.data.\*.permission_query_errors.\*.error | string | | |
action_result.data.\*.permission_query_errors.\*.exception_type | string | | |
action_result.data.\*.cmdlet_proxy_diagnostics | string | | |
action_result.data.\*.cmdlet_proxy_diagnostics_status | string | | |
action_result.summary.status | string | | |
action_result.summary.handling | string | | |
action_result.summary.runbook_version | string | | |
action_result.summary.runbook_build_id | string | | |
action_result.summary.observed_release_status | string | | |
action_result.summary.cmdlet_proxy_diagnostics_status | string | | |
action_result.summary.rbac_diagnostics_status | string | | |
action_result.summary.rbac_diagnostics_reason | string | | |
action_result.summary.missing_cmdlets.\* | string | | |
action_result.summary.missing_cmdlet_count | numeric | | |
action_result.summary.quarantine_role_present | boolean | | True False |
action_result.summary.service_principal_registered | boolean | | True False |
action_result.summary.role_assignment_matches_identity | boolean | | True False |
action_result.summary.quarantine_role_present_evaluation | string | | |
action_result.summary.service_principal_registered_evaluation | string | | |
action_result.summary.role_assignment_matches_identity_evaluation | string | | |
action_result.summary.quarantine_role_group_total_count | numeric | | |
action_result.summary.quarantine_role_group_inspected_count | numeric | | |
action_result.summary.quarantine_role_group_inspection_truncated | boolean | | True False |
action_result.summary.permission_query_error_count | numeric | | |
action_result.summary.permission_query_error_retained_count | numeric | | |
action_result.summary.permission_query_error_dropped_count | numeric | | |
action_result.summary.permission_query_errors_truncated | boolean | | True False |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

______________________________________________________________________

Auto-generated Splunk SOAR Connector documentation.

Copyright 2026 Splunk Inc.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and limitations under the License.
