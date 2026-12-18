# -*- coding: utf-8 -*-
from openerp import http

# class WarrantyCheck(http.Controller):
#     @http.route('/warranty_check/warranty_check/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/warranty_check/warranty_check/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('warranty_check.listing', {
#             'root': '/warranty_check/warranty_check',
#             'objects': http.request.env['warranty_check.warranty_check'].search([]),
#         })

#     @http.route('/warranty_check/warranty_check/objects/<model("warranty_check.warranty_check"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('warranty_check.object', {
#             'object': obj
#         })