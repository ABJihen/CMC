# -*- coding: utf-8 -*-
from openerp import http

# class StockTracking(http.Controller):
#     @http.route('/stock_tracking/stock_tracking/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/stock_tracking/stock_tracking/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('stock_tracking.listing', {
#             'root': '/stock_tracking/stock_tracking',
#             'objects': http.request.env['stock_tracking.stock_tracking'].search([]),
#         })

#     @http.route('/stock_tracking/stock_tracking/objects/<model("stock_tracking.stock_tracking"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('stock_tracking.object', {
#             'object': obj
#         })