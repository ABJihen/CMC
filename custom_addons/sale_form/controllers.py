# -*- coding: utf-8 -*-
from openerp import http

# class SaleForm(http.Controller):
#     @http.route('/sale_form/sale_form/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/sale_form/sale_form/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('sale_form.listing', {
#             'root': '/sale_form/sale_form',
#             'objects': http.request.env['sale_form.sale_form'].search([]),
#         })

#     @http.route('/sale_form/sale_form/objects/<model("sale_form.sale_form"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('sale_form.object', {
#             'object': obj
#         })