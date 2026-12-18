# -*- coding: utf-8 -*-
from openerp import http

# class StockPickingGenerateQuotation(http.Controller):
#     @http.route('/stock_picking_generate_quotation/stock_picking_generate_quotation/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/stock_picking_generate_quotation/stock_picking_generate_quotation/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('stock_picking_generate_quotation.listing', {
#             'root': '/stock_picking_generate_quotation/stock_picking_generate_quotation',
#             'objects': http.request.env['stock_picking_generate_quotation.stock_picking_generate_quotation'].search([]),
#         })

#     @http.route('/stock_picking_generate_quotation/stock_picking_generate_quotation/objects/<model("stock_picking_generate_quotation.stock_picking_generate_quotation"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('stock_picking_generate_quotation.object', {
#             'object': obj
#         })