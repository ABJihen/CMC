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
import time
from datetime import datetime
from openerp import tools
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
SORTABLE_FUNC_FIELD = ('product_qty_out', 'product_qty_in', 'product_stk_qty')

def condition(operand, left, right):
    if operand == '=':
        operand = '=='
    return eval(' '.join((str(left),operand,str(right))))
    
class product_product(models.Model):
    _inherit = "product.product"

    @api.cr_uid_ids_context 
    def _search_fnct(self, cr, uid, args, qty_type, context=None):
        context = context or {}
        ids = self.search(cr, uid, [], context=context)
        qty_products = self.read(cr, uid, ids, [qty_type], context=context)
        res = []
        for q in qty_products:
            if condition(args[0][1], q[qty_type], args[0][2]): 
                res.append(q['id'])
        return [('id', 'in', res)]
        
    @api.cr_uid_ids_context     
    def _search_product_qty_out(self, cr, uid, obj, name, args, context):
        return self._search_fnct(cr, uid, args, 'product_qty_out', context)
        
    @api.cr_uid_ids_context     
    def _search_product_qty_in(self, cr, uid, obj, name, args, context):
        return self._search_fnct(cr, uid, args, 'product_qty_in', context)
        
    @api.cr_uid_ids_context     
    def _search_product_stk_qty(self, cr, uid, obj, name, args, context):
        return self._search_fnct(cr, uid, args, 'product_stk_qty', context)
        
    @api.one
    @api.depends('product_tmpl_id.standard_price','product_tmpl_id.qty_available')
    def _get_value(self):      
        date_from = self._context.get('date_from', time.strftime('2014-01-01'))
        date_to = self._context.get('date_to', time.strftime('%Y-12-31'))

        sqlstr=""" SELECT                              
                            sum(
                                (CASE WHEN st.code = 'outgoing' THEN
                                         (sm.product_qty * pu.factor / pu2.factor)
                                      ELSE 0.0 
                                END)
                            ) as product_qty_out,
                            sum(
                                (CASE WHEN st.code = 'incoming' THEN
                                         (sm.product_qty * pu.factor / pu2.factor)
                                      ELSE 0.0 
                                END)
                            ) as product_qty_in              
                        FROM
                            stock_move sm
                            LEFT JOIN stock_picking sp ON (sm.picking_id=sp.id)
                            LEFT JOIN product_uom pu ON (sm.product_uom=pu.id)
                            LEFT JOIN product_uom pu2 ON (sm.product_uom=pu2.id)
                            INNER JOIN stock_picking_type st ON (sp.picking_type_id = st.id)
                        WHERE sm.state='done' and sm.product_id = %s and (sm.date>=%s and sm.date<=%s)
            """
        self._cr.execute(sqlstr, (self.id, date_from, date_to))
        result = self._cr.fetchall()[0]
        self.product_qty_out = result[0] and result[0] or 0.0
        self.product_qty_in = result[1] and result[1] or 0.0
        self.product_stk_qty =  self.product_tmpl_id.qty_available
        self.value = (self.product_stk_qty>0 and self.product_stk_qty or 0.0) * self.product_tmpl_id.standard_price    
            
    product_stk_qty=fields.Float(compute='_get_value', string='Quantite In Stock', multi='get_value', search='_search_product_stk_qty')
    product_qty_in=fields.Float(compute='_get_value', string='Total In', multi='get_value', search='_search_product_qty_in')
    product_qty_out=fields.Float(compute='_get_value', string='Total Out', multi='get_value', search='_search_product_qty_out')
    value=fields.Float(compute='_get_value', string='Stock Value', multi='get_value')
        
class stock_move(models.Model):

    _inherit = "stock.move" 
    
    product_brand_id=fields.Many2one(related='product_id.product_brand_id', relation='product.brand', string='Product Brand', store=False)
    state_id=fields.Many2one(related='partner_id.state_id', relation='res.country.state', string='Partner State', store=False)
    product_code=fields.Char(related='product_id.default_code', string='Internal Reference', store=False)
    product_name=fields.Char(related='product_id.name_template', string='Name', store=False)
    partner=fields.Many2one(related='picking_id.partner_id', relation='res.partner', string='Partner', store=False)


class stock_date(models.Model):
    _name = "stock.date"
    _description = "Stock quantity of product in a date"
    _auto = False


    @api.one
    def _get_value(self):
        data = self._context.get('data')
        date = data['date']
        self.date=date
        sql_querry = """SELECT st.qty_stock_after_move FROM stock_move st WHERE st.product_id=%s and st.date<=%s and st.state= 'done' and st.qty_stock_after_move >= 0 order by st.date desc limit 1"""
        self._cr.execute(sql_querry, (self.product_id.id,date))
        result = self._cr.fetchone()
        if result:
            self.stock_qty = result[0]
        else:
            self.stock_qty = 0.0
            self.stock_qty_info= 'stock quantity not exist for this date'





    product_id =fields.Many2one('product.product', string='Product')
    categ_id = fields.Many2one('product.category', 'Product Category', required=True)
    classe = fields.Many2one('product.category', string="Class")
    loc_rack = fields.Char( string='Rack', )
    loc_row = fields.Char( string='Row', )
    loc_case = fields.Char( string='Case',)

    date = fields.Date('Date', compute='_get_value',  multi='_get_value', store=False, )
    stock_qty =fields.Float( string="stock qty", compute='_get_value', store=False, multi='_get_value')
    # stock_qty_info= fields.Selection(string="stock quantity info",
    #                                  selection=[('exist', 'move exist for this date'),  ('not_exist', 'move not exist for this date')])

    stock_qty_info = fields.Char( string='stock quantity info', compute='_get_value', store=False, multi='_get_value')


    def init(self, cr):

        tools.drop_view_if_exists(cr, 'stock_date')
        cr.execute("""
                    CREATE OR REPLACE view stock_date AS (
                    SELECT 
                    pp.id as id,
                    pp.id as product_id,
                    pt.categ_id ,
                    pt.classe  as  classe,
                    pt.loc_rack as  loc_rack,
                    pt.loc_row as  loc_row,
                    pt.loc_case as  loc_case
                    
                    FROM
                        product_product pp,
                        product_template pt
                        
                    WHERE pp.product_tmpl_id= pt.id 
                    
                       )
                    """, )




# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: