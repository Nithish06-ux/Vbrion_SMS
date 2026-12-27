// Feature-flag middleware that verifies the requested module tier/key is enabled for the tenant.
export const moduleGuard = (moduleKey) => async (req, res, next) => {
  // TODO: Check req.tenant.enabledModules for moduleKey before allowing access.
  req.moduleKey = moduleKey;
  return next();
};
