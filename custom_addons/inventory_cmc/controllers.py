# -*- coding: utf-8 -*-
from openerp import http

# class InventoryCmc(http.Controller):
#     @http.route('/inventory_cmc/inventory_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/inventory_cmc/inventory_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('inventory_cmc.listing', {
#             'root': '/inventory_cmc/inventory_cmc',
#             'objects': http.request.env['inventory_cmc.inventory_cmc'].search([]),
#         })

#     @http.route('/inventory_cmc/inventory_cmc/objects/<model("inventory_cmc.inventory_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('inventory_cmc.object', {
#             'object': obj
#         })