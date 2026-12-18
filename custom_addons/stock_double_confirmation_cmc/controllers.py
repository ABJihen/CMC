# -*- coding: utf-8 -*-
from openerp import http

# class StockDoubleConfirmationCmc(http.Controller):
#     @http.route('/stock_double_confirmation_cmc/stock_double_confirmation_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/stock_double_confirmation_cmc/stock_double_confirmation_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('stock_double_confirmation_cmc.listing', {
#             'root': '/stock_double_confirmation_cmc/stock_double_confirmation_cmc',
#             'objects': http.request.env['stock_double_confirmation_cmc.stock_double_confirmation_cmc'].search([]),
#         })

#     @http.route('/stock_double_confirmation_cmc/stock_double_confirmation_cmc/objects/<model("stock_double_confirmation_cmc.stock_double_confirmation_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('stock_double_confirmation_cmc.object', {
#             'object': obj
#         })