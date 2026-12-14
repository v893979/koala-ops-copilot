# Infrastructure for the capstone (Chapter 20). Apply with:
#   terraform init && terraform apply -var project_id=YOUR_PROJECT
terraform {
  required_version = ">= 1.6"
  required_providers {
    google = { source = "hashicorp/google", version = ">= 6.0" }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

locals {
  apis = [
    "aiplatform.googleapis.com",        # Gemini Enterprise Agent Platform
    "run.googleapis.com",
    "cloudbuild.googleapis.com",
    "artifactregistry.googleapis.com",
    "bigquery.googleapis.com",
    "modelarmor.googleapis.com",
    "logging.googleapis.com",
    "cloudtrace.googleapis.com",
    "cloudresourcemanager.googleapis.com",
  ]
}

resource "google_project_service" "apis" {
  for_each           = toset(local.apis)
  service            = each.value
  disable_on_destroy = false
}

resource "google_artifact_registry_repository" "koala" {
  location      = var.region
  repository_id = "koala"
  format        = "DOCKER"
  depends_on    = [google_project_service.apis]
}

# One service account per workload: least privilege (Chapter 14).
resource "google_service_account" "mcp" {
  account_id   = "koala-mcp"
  display_name = "Koala ticketing MCP server"
}

resource "google_service_account" "inventory" {
  account_id   = "koala-inventory"
  display_name = "Koala inventory A2A agent"
}

resource "google_project_iam_member" "inventory_model_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.inventory.email}"
}

# Sample order data in BigQuery for ORDERS_BACKEND=bigquery.
resource "google_bigquery_dataset" "koala" {
  dataset_id = "koala"
  location   = "US"
  depends_on = [google_project_service.apis]
}

resource "google_bigquery_table" "orders" {
  dataset_id          = google_bigquery_dataset.koala.dataset_id
  table_id            = "orders"
  deletion_protection = false
  schema = jsonencode([
    { name = "order_id", type = "STRING", mode = "REQUIRED" },
    { name = "customer_id", type = "STRING", mode = "REQUIRED" },
    { name = "status", type = "STRING" },
    { name = "item", type = "STRING" },
    { name = "sku", type = "STRING" },
    { name = "amount_aud", type = "NUMERIC" },
    { name = "order_date", type = "DATE" },
    { name = "delivered_date", type = "DATE" },
  ])
}

# A budget alert keeps student projects inside their credits (Appendix A).
# Uncomment and set your billing account ID to use it.
# resource "google_billing_budget" "student" {
#   billing_account = "XXXXXX-XXXXXX-XXXXXX"
#   display_name    = "koala-capstone"
#   amount { specified_amount { currency_code = "USD", units = "50" } }
#   threshold_rules { threshold_percent = 0.5 }
#   threshold_rules { threshold_percent = 0.9 }
# }

output "artifact_repo" {
  value = google_artifact_registry_repository.koala.id
}
