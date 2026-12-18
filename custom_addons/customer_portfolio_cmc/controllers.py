# -*- coding: utf-8 -*-
from openerp import http

# class CustomerPortfolioCmc(http.Controller):
#     @http.route('/customer_portfolio_cmc/customer_portfolio_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/customer_portfolio_cmc/customer_portfolio_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('customer_portfolio_cmc.listing', {
#             'root': '/customer_portfolio_cmc/customer_portfolio_cmc',
#             'objects': http.request.env['customer_portfolio_cmc.customer_portfolio_cmc'].search([]),
#         })

#     @http.route('/customer_portfolio_cmc/customer_portfolio_cmc/objects/<model("customer_portfolio_cmc.customer_portfolio_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('customer_portfolio_cmc.object', {
#             'object': obj
#         })