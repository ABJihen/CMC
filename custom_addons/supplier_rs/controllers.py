# -*- coding: utf-8 -*-
from openerp import http

# class SupplierRs(http.Controller):
#     @http.route('/supplier_rs/supplier_rs/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/supplier_rs/supplier_rs/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('supplier_rs.listing', {
#             'root': '/supplier_rs/supplier_rs',
#             'objects': http.request.env['supplier_rs.supplier_rs'].search([]),
#         })

#     @http.route('/supplier_rs/supplier_rs/objects/<model("supplier_rs.supplier_rs"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('supplier_rs.object', {
#             'object': obj
#         })