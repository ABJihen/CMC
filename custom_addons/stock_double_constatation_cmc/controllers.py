# -*- coding: utf-8 -*-
from openerp import http

# class StockDoubleConstatationCmc(http.Controller):
#     @http.route('/stock_double_constatation_cmc/stock_double_constatation_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/stock_double_constatation_cmc/stock_double_constatation_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('stock_double_constatation_cmc.listing', {
#             'root': '/stock_double_constatation_cmc/stock_double_constatation_cmc',
#             'objects': http.request.env['stock_double_constatation_cmc.stock_double_constatation_cmc'].search([]),
#         })

#     @http.route('/stock_double_constatation_cmc/stock_double_constatation_cmc/objects/<model("stock_double_constatation_cmc.stock_double_constatation_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('stock_double_constatation_cmc.object', {
#             'object': obj
#         })