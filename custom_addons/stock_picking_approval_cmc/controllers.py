# -*- coding: utf-8 -*-
from openerp import http

# class StockPickingApprovalCmc(http.Controller):
#     @http.route('/stock_picking_approval_cmc/stock_picking_approval_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/stock_picking_approval_cmc/stock_picking_approval_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('stock_picking_approval_cmc.listing', {
#             'root': '/stock_picking_approval_cmc/stock_picking_approval_cmc',
#             'objects': http.request.env['stock_picking_approval_cmc.stock_picking_approval_cmc'].search([]),
#         })

#     @http.route('/stock_picking_approval_cmc/stock_picking_approval_cmc/objects/<model("stock_picking_approval_cmc.stock_picking_approval_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('stock_picking_approval_cmc.object', {
#             'object': obj
#         })