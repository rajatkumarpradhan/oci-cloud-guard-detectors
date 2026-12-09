resource "oci_ons_notification_topic" "cloud_guard" {
  compartment_id = var.compartment_ocid
  name           = "cloud-guard-problems"
}

resource "oci_ons_subscription" "email" {
  compartment_id = var.compartment_ocid
  topic_id       = oci_ons_notification_topic.cloud_guard.id
  protocol       = "EMAIL"
  endpoint       = var.alarm_email
}

resource "oci_cloud_guard_target" "subtree" {
  compartment_id       = var.compartment_ocid
  display_name         = "subtree-target"
  description          = "Cloud Guard target covering the whole compartment subtree"
  target_resource_id   = var.compartment_ocid
  target_resource_type = "COMPARTMENT"

  target_detector_recipes {
    detector_recipe_id = var.detector_recipe_id
  }

  target_responder_recipes {
    responder_recipe_id = var.responder_recipe_id
  }

  freeform_tags = {
    project = "oci-cloud-guard-detectors"
  }
}

resource "oci_events_rule" "cloud_guard_problem" {
  compartment_id = var.compartment_ocid
  display_name   = "cloud-guard-problem-detected"
  is_enabled     = true
  condition = jsonencode({
    eventType = ["com.oraclecloud.cloudguard.problemdetected"]
  })

  actions {
    action {
      action_type = "ONS"
      is_enabled  = true
      topic_id    = oci_ons_notification_topic.cloud_guard.id
      description = "route Cloud Guard problems to email"
    }
  }

  freeform_tags = {
    project = "oci-cloud-guard-detectors"
  }
}
