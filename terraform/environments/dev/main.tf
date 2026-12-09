module "recipes" {
  source           = "../../modules/recipes"
  compartment_ocid = var.compartment_ocid
}

module "target" {
  source              = "../../modules/target"
  compartment_ocid    = var.compartment_ocid
  detector_recipe_id  = module.recipes.detector_recipe_id
  responder_recipe_id = module.recipes.responder_recipe_id
  alarm_email         = var.alarm_email
}
