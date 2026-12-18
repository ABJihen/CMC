# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################



import xmlrpclib
import ssl
import time
from openerp import models, fields, api, _

import logging



class product_product(models.Model):
    _name = "product.product"
    _inherit = "product.product"
    _description = "Product Margin Analysis"


    @api.one
    def _get_product_margin_value(self):
       
        product_margin=0.0
       
        if (self.product_tmpl_id):
            company=self.product_tmpl_id.company_id
            if(company):
                to_currency = company.currency_id
                from_amount= self.currency_list_price
                date_ctx = {'date': time.strftime('%Y-%m-%d')}
                currency = company.sale_price_currency_id.with_context((date_ctx)) 
                prix_v_converti= currency.compute(from_amount, to_currency )
                if(prix_v_converti>0 and self.standard_price>0):
                    self.product_margin= ((prix_v_converti/self.standard_price) -1 )*100
                  
                else:
                    self.product_margin=0.0

    @api.one
    def _get_sale_value(self):
                 
        from_date = self._context.get('from_date')
        to_date = self._context.get('to_date')
        if to_date and from_date:
            sqlstr=""" SELECT                              
                    sum(  il.quantity ) as  product_qty_saled,
                    sum(  il.price_subtotal) as sale_value              
                    FROM
                    account_invoice_line  il     
                    LEFT JOIN account_invoice ai ON (il.invoice_id=ai.id)
    
                    WHERE ai.state IN ('open' ,'paid') and ai.type='out_invoice' and il.product_id = %s and ai.date_invoice>=%s and ai.date_invoice<=%s
            """
            self.env.cr.execute(sqlstr, (self.id,from_date,to_date))
            result = self.env.cr.fetchall()[0]
        elif from_date:
            sqlstr=""" SELECT                              
                    sum(  il.quantity ) as  product_qty_saled,
                    sum(  il.price_subtotal) as sale_value              
                    FROM
                    account_invoice_line  il     
                    LEFT JOIN account_invoice ai ON (il.invoice_id=ai.id)
    
                    WHERE ai.state IN ('open' ,'paid') and ai.type='out_invoice' and il.product_id = %s and ai.date_invoice>=%s 
            """
            self.env.cr.execute(sqlstr, (self.id, from_date))
            result = self.env.cr.fetchall()[0]
        elif to_date:
                sqlstr=""" SELECT                              
                        sum(  il.quantity ) as  product_qty_saled,
                        sum(  il.price_subtotal) as sale_value              
                        FROM
                        account_invoice_line  il     
                        LEFT JOIN account_invoice ai ON (il.invoice_id=ai.id)
        
                        WHERE ai.state IN ('open' ,'paid') and ai.type='out_invoice' and il.product_id = %s and ai.date_invoice<=%s
                """
                self.env.cr.execute(sqlstr, (self.id, to_date))
                result = self.env.cr.fetchall()[0]
        else:
            sqlstr=""" SELECT                              
                    sum(  il.quantity ) as  product_qty_saled,
                    sum(  il.price_subtotal) as sale_value              
                    FROM
                    account_invoice_line  il     
                    LEFT JOIN account_invoice ai ON (il.invoice_id=ai.id)
    
                    WHERE ai.state IN ('open' ,'paid') and ai.type='out_invoice' and il.product_id = %s
            """
            self.env.cr.execute(sqlstr, (self.id, ))
            result = self.env.cr.fetchall()[0]
	    
        self.product_qty_saled = result[0] and result[0] or 0.0
        self.sale_value = result[1] and result[1] or 0.0
        
        
    product_margin = fields.Float(compute='_get_product_margin_value', string='Margin')
    product_qty_saled = fields.Float(compute='_get_sale_value', string='Quantity Saled', multi='_get_sale_value')
    sale_value = fields.Float(compute='_get_sale_value', string='Sale Value', multi='_get_sale_value')



class stock_move(models.Model):

    _inherit = "stock.move" 


    @api.one
    @api.depends('product_uom_qty_sale', 'product_qty')
    def _cal_product_deliver_qty(self):
       
        a= self.product_uom_qty_sale
        b= self.product_qty
        self.product_deliver_qty = a-b

    @api.one
    @api.depends('categ_id', 'partner')
    def _get_salesman_id(self):
        rel = self.env['partner.categ.rel'].search([('categ_id','=',self.categ_id.id), ('partner_id', '=', self.partner.id)])
        if not rel:
            rel = self.env['partner.categ.rel'].search(
                [('categ_id', '=', self.classe.id), ('partner_id', '=', self.partner.id)])
        if rel:
            self.salesman_id = rel[0].salesman_id



    @api.one
    def _get_percentage_qty_rest(self):
        if self.qty_sold_n_1 > 0:
            res=(100*self.product_qty)/self.qty_sold_n_1
            self.percentage_qty_rest= round(res,2)

    @api.one
    def _calc_qty_distant_server(self, server_name):
        qty = 'Pas de connexion'
        target_servers = self.env['purchase.synchronization.target.server'].search_read([('name', '=', server_name)])
        target_connection = False
        product = False
        if target_servers:
            host_target = target_servers[0]['host']
            port_target = int(target_servers[0]['port'])
            db_target = target_servers[0]['db_name']
            username_target = target_servers[0]['user']
            password_target = target_servers[0]['password']

            if (port_target):
                url1_target = '%s:%d/xmlrpc/2/common' % (host_target, port_target)
                url2_target = '%s:%d/xmlrpc/2/object' % (host_target, port_target)
            else:
                url1_target = '%s/xmlrpc/2/common' % (host_target)
                url2_target = '%s/xmlrpc/2/object' % (host_target)
            if ('https' in host_target):
                ssl.PROTOCOL_SSLv23 = ssl.PROTOCOL_TLSv1
                common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False,
                                                      context=ssl._create_unverified_context())
                uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False,
                                                          context=ssl._create_unverified_context())
            else:
                common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False)
                uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False)

            if uid_target:
                product = target_connection.execute_kw(db_target, uid_target, password_target, 'product.product',
                                                       'search_read',
                                                       [[['default_code', '=', self.product_id.default_code]]], {
                                                           'fields': ['qty_available'], 'limit': 1})
                if product:
                    qty = product[0]['qty_available']
                else:
                    qty = 'Produit Inexistant'

        return qty

    @api.one
    def _get_qty_available_dist_srv(self, server_name):
        qty = 'Pas de connexion'
        try:
            qty = self._calc_qty_distant_server(server_name)
        except Exception:
            logger = logging.getLogger('Erreur')
            logger.exception("Pb Connexion")
        finally:
            return qty[0]



    @api.one
    def _get_order_state(self):
        self.order_state = _('untreated')
        purchase_lines = self.env['purchase.order.line'].search(
            [('product_id', '=', self.product_id.id), ('order_id.state', 'in', ('confirmed','approved')),('order_id.shipped', '=', False),('order_id.closed_partial', '=', False)])
        if purchase_lines:
            self.order_state = _('Commanded')



    classe = fields.Many2one(related='product_id.classe', string='Product Classe', store=False)
    categ_id = fields.Many2one(related='product_id.categ_id', string='Product Category', store=False)
    supplier_id = fields.Many2one(related='product_id.seller_id', string='Supplier', store=False)
    contact_id = fields.Many2one(related='supplier_id.user_id', string='Contact', store=False)
    product_uom_qty_sale = fields.Float(related='procurement_id.sale_line_id.product_uom_qty', string='Qty', store=False)
    date_write = fields.Datetime(related='picking_id.date', string='Date', store=False)
    partner = fields.Many2one(related='picking_id.partner_id',  string='Partner', store=False)
    product_deliver_qty = fields.Float(compute='_cal_product_deliver_qty',  readonly=True, string="Deliver Qty", store=False)
    salesman_id = fields.Many2one('res.partner', string='Salesman', compute='_get_salesman_id', store=False)
    product_available_qty = fields.Float(related='product_id.qty_available',  readonly=True, string="Quantity On Hand")
    qty_sold_n_1 = fields.Float(related='product_id.qty_sold_n_1', string='Quantity sold N-1', sotre=False )
    confirmed_supplier_order = fields.Float(related='product_id.confirmed_supplier_order', string='Confirmed supplier order', store=False)
    nbr_customers_n_1 = fields.Float(related='product_id.nbr_customers_n_1', string='Number of customers N-1', store=False)
    product_tmpl_id = fields.Many2one(related='product_id.product_tmpl_id', string='Product', store=False)
    nbr_sales_n_1 = fields.Float(related='product_id.nbr_sales_n_1', string='Number of sales N-1', store=False)
    currency_list_price=fields.Float(related='product_id.currency_list_price', string='List price', store=False)
    standard_price=fields.Float(related='product_id.standard_price', string='Standard price', store=False)
    percentage_qty_rest = fields.Float(compute='_get_percentage_qty_rest', string='Percentage rest quantity en %', store=False)
    force_treated = fields.Boolean('Force treated',default=False)
    order_state = fields.Char(string='Order state',compute='_get_order_state', default="untreated")
    ref_bl_global = fields.Char(string='reference global BC')


    @api.multi
    def action_force_treated(self):
        self.write({'force_treated':True})
        return True

    @api.multi
    def action_show_qty(self):
        view_id = self.env['ir.model.data'].get_object_reference('sale_reporting','qty_show_wizard_form_view')
        view_id = view_id[1]
        parameter_obj = self.env['ir.config_parameter']
        srv = parameter_obj.get_param('name_distant_server')
        servers = srv.split(',')
        message = "La quantité en stock de l'article: " + str(self.product_id.default_code) + " dans : \n"
        for srv in servers:
            message= message + "               - " + str(srv) +" :  " \
                     "" + str(self._get_qty_available_dist_srv(srv)) + "\n"
        return {
            'name': _("Information"),
            'view_type': 'form',
            'view_mode': 'form',
            'view_id': view_id,
            'res_model': 'qty.show.wizard',
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': {'default_message': message},
        }




class show_qty_wizard(models.TransientModel):
    _name = 'qty.show.wizard'



    message = fields.Text(string="Message: ", readonly=True)





class stock_picking(models.Model):

    _inherit = "product.product"
          
    write_date = fields.Datetime('Write Date', readonly=True)










