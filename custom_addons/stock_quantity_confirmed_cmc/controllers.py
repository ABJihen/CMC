# -*- coding: utf-8 -*-
from openerp import http

# class StockQuantityConfirmedCmc(http.Controller):
#     @http.route('/stock_quantity_confirmed_cmc/stock_quantity_confirmed_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/stock_quantity_confirmed_cmc/stock_quantity_confirmed_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('stock_quantity_confirmed_cmc.listing', {
#             'root': '/stock_quantity_confirmed_cmc/stock_quantity_confirmed_cmc',
#             'objects': http.request.env['stock_quantity_confirmed_cmc.stock_quantity_confirmed_cmc'].search([]),
#         })

#     @http.route('/stock_quantity_confirmed_cmc/stock_quantity_confirmed_cmc/objects/<model("stock_quantity_confirmed_cmc.stock_quantity_confirmed_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('stock_quantity_confirmed_cmc.object', {
#             'object': obj
#         })