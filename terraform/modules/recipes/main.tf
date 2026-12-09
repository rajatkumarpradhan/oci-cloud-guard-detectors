resource "oci_cloud_guard_detector_recipe" "baseline" {
  compartment_id = var.compartment_ocid
  display_name   = "baseline-detector-recipe"
  description    = "Detector rules kept on for the whole compartment subtree"

  freeform_tags = {
    project = "oci-cloud-guard-detectors"
  }
}

resource "oci_cloud_guard_responder_recipe" "baseline" {
  compartment_id             = var.compartment_ocid
  display_name               = "baseline-responder-recipe"
  description                = "Responder rules paired with the baseline detectors"
  source_responder_recipe_id = oci_cloud_guard_detector_recipe.baseline.id

  freeform_tags = {
    project = "oci-cloud-guard-detectors"
  }
}
