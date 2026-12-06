---
document_id: dev_iac_001
title: Infrastructure as Code Guidelines
department: DevOps
section: Infrastructure
document_type: technical
version: 1.0
access_level: DEVOPS
---
# Infrastructure as Code Guidelines

## What Is Infrastructure as Code
Infrastructure as code defines computing infrastructure through declarative configuration files rather than manual provisioning. The same version control, code review, and deployment practices used for application code apply to infrastructure definitions. This makes infrastructure reproducible, auditable, and consistent across environments.

## Declarative vs Imperative
Prefer declarative configuration, which describes the desired end state, over imperative scripts, which describe the steps to reach it. Declarative tools can detect drift and reconcile the infrastructure to the declared state. The tool handles the ordering and dependency resolution, reducing the risk of manual errors.

## State Management
Infrastructure tools maintain a state file that records the current infrastructure. Store the state file in a shared, remote backend with locking to prevent concurrent modifications. Never edit the state file manually. Enable state encryption to protect sensitive values. Back up state regularly.

## Environment Parity
Use the same configuration for all environments with environment-specific values parameterized through variables. Avoid maintaining separate configurations per environment. Parameterization ensures that staging environments match production as closely as possible, reducing deployment risk.

## Modularity
Organize infrastructure code into reusable modules. Each module should encapsulate a logical component such as a database, network, or compute cluster. Modules accept input variables and produce outputs. Well-designed modules reduce duplication and make infrastructure easier to understand and maintain.

## Version Control
Store all infrastructure code in version control. Every infrastructure change goes through a pull request with review. The commit history provides an audit trail of who changed what and when. Tag releases to mark infrastructure versions that correspond to application deployments.

## Drift Detection
Infrastructure drift occurs when the actual state diverges from the declared state, usually due to manual changes. Run drift detection regularly and investigate discrepancies. Reconcile drift by updating the code to match reality or by reverting the manual changes. Unmanaged drift leads to unpredictable environments.

## Secrets in Infrastructure
Never hardcode secrets in infrastructure code. Use a secret manager or environment-specific variable files that are not committed to version control. Reference secrets by name in the configuration and inject them at deployment time. Audit which infrastructure components reference which secrets.
