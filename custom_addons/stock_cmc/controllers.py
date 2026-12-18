# -*- coding: utf-8 -*-
from openerp import http

# class StockCmc(http.Controller):
#     @http.route('/stock_cmc/stock_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/stock_cmc/stock_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('stock_cmc.listing', {
#             'root': '/stock_cmc/stock_cmc',
#             'objects': http.request.env['stock_cmc.stock_cmc'].search([]),
#         })

#     @http.route('/stock_cmc/stock_cmc/objects/<model("stock_cmc.stock_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('stock_cmc.object', {
#             'object': obj
#         })