// Request handlers for the pedagogy/portfolios module scoped by req.tenantId.
export const listPortfolios = async (req, res, next) => {
  try {
    // TODO: Query portfolios records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'portfolios', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createPortfolios = async (req, res, next) => {
  try {
    // TODO: Create portfolios record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'portfolios', data: null });
  } catch (err) {
    next(err);
  }
};
