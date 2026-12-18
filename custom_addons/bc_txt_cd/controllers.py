# -*- coding: utf-8 -*-
from openerp import http

# class BcTxtCd(http.Controller):
#     @http.route('/bc_txt_cd/bc_txt_cd/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/bc_txt_cd/bc_txt_cd/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('bc_txt_cd.listing', {
#             'root': '/bc_txt_cd/bc_txt_cd',
#             'objects': http.request.env['bc_txt_cd.bc_txt_cd'].search([]),
#         })

#     @http.route('/bc_txt_cd/bc_txt_cd/objects/<model("bc_txt_cd.bc_txt_cd"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('bc_txt_cd.object', {
#             'object': obj
#         })