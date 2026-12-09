mock_provider "oci" {}

variables {
  region           = "ap-mumbai-1"
  tenancy_ocid     = "ocid1.tenancy.oc1..tftest"
  compartment_ocid = "ocid1.compartment.oc1..tftest"
  alarm_email      = "tftest@example.com"
}

run "recipes_paired" {
  command = apply
  assert {
    condition     = module.recipes.test_surface.paired
    error_message = "responder recipe must be cloned from the baseline detector recipe"
  }
}

run "target_is_compartment" {
  command = plan
  assert {
    condition     = module.target.test_surface.target_type == "COMPARTMENT"
    error_message = "target must scope to the compartment subtree"
  }
  assert {
    condition     = module.target.test_surface.target_resource == var.compartment_ocid
    error_message = "target resource must be the configured compartment"
  }
}

run "both_recipes_attached" {
  command = apply
  assert {
    condition     = module.target.test_surface.detector_attached && module.target.test_surface.responder_attached
    error_message = "target must attach both the detector and responder recipes"
  }
}

run "problem_rule_enabled" {
  command = plan
  assert {
    condition     = module.target.test_surface.rule_enabled && module.target.test_surface.action_is_ons
    error_message = "problem-detected rule must be enabled with an ONS action"
  }
}

run "problem_rule_dest_topic" {
  command = apply
  assert {
    condition     = module.target.test_surface.dest_is_topic
    error_message = "problem rule must deliver to the Cloud Guard alerts topic"
  }
}
