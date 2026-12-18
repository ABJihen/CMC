# -*- coding: utf-8 -*-
from openerp import http

# class CurrencyCmc(http.Controller):
#     @http.route('/currency_cmc/currency_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/currency_cmc/currency_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('currency_cmc.listing', {
#             'root': '/currency_cmc/currency_cmc',
#             'objects': http.request.env['currency_cmc.currency_cmc'].search([]),
#         })

#     @http.route('/currency_cmc/currency_cmc/objects/<model("currency_cmc.currency_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('currency_cmc.object', {
#             'object': obj
#         })