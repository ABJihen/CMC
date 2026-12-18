# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2008 Tiny SPRL (<http://tiny.be>). All Rights Reserved
#    $Id$
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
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
from openerp import models, fields, api, _
from openerp import tools
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp


class product_pricelist_item(models.Model):
    _name = "product.pricelist.item"
    _inherit = ['product.pricelist.item', 'mail.thread']

    @api.one      
    def _compute_price(self):
        pricelist_obj = self.env['product.pricelist'].browse([self.price_list_id and self.price_list_id.id])
        if self.product_id:
            price = pricelist_obj.price_get(self.product_id.id, 1)
            price = self.price_list_id and price.get(self.price_list_id.id)
            self.price_result = price
        else:
            self.price_result = 0.0
   
    #old.api    
    def _price_field_get(self, cr, uid, context=None):
        pt = self.pool.get('product.price.type')
        ids = pt.search(cr, uid, [], context=context)
        result = []
        for line in pt.browse(cr, uid, ids, context=context):
            result.append((line.id, line.name))

        result.append((-1, _('Other Pricelist')))
        result.append((-2, _('Supplier Prices on the product form')))
        return result

    @api.one
    def _get_partner_name(self):
        name=''
        partners= self.env['res.partner'].search([('property_product_pricelist','=',self.price_list_id.id)])
        for partner in partners:
            if name:
                name=str(name)+', '+partner.name
            else:
                name=partner.name
        self.partner_name=name

    @api.one
    def _get_last_invoice_date(self):
        partners= self.env['res.partner'].search([('property_product_pricelist','=',self.price_list_id.id)])
        if partners and self.product_id:
            line_invoice=self.env['line.invoice.margin'].search([('partner_id','in',partners.ids),('product_id','=',self.product_id.id)],limit=1,order='date DESC')
            if line_invoice:
                self.last_invoice_date=line_invoice.date

    @api.one
    def _get_standard_price(self):
        if(self.product_id):
            self.standard_price=self.product_id.standard_price * (1/self.price_list_id.currency_id.current_sale_currency_rate)
    @api.one
    def _get_purchase_cost_price(self):
        if(self.product_id):
            self.purchase_cost_price=self.product_id.purchase_cost_price * (1/self.price_list_id.currency_id.current_sale_currency_rate)

    @api.one
    def _get_margin_cr(self):
        if(self.product_id and self.purchase_cost_price):
            self.margin_cr=((self.price_result - self.purchase_cost_price )/self.purchase_cost_price) *100

    @api.one
    def _get_margin_pv(self):
        if(self.product_id and self.price_result):
            self.margin_pv=((self.price_result - self.purchase_cost_price )/self.price_result) *100

    active = fields.Boolean('Active', help="The active field allows you to hide the item without removing it.",default=True)
    #partner_name = fields.Char(compute='_get_partner_name', string='partner')
    last_invoice_date = fields.Date(compute='_get_last_invoice_date', string='Last Invoice Date')
    visible_discount = fields.Boolean(string='Visible Discount', default=True)
    price_result = fields.Float(compute='_compute_price', string='Result Price', digits=dp.get_precision('Product Price'))
    note = fields.Text(string='Note')
    name = fields.Char(string='Rule Name', help="Explicit rule name for this pricelist line.", track_visibility='always')
    product_id = fields.Many2one('product.product', string='Product', ondelete='cascade', help="Specify a product if this rule only applies to one product. Keep empty otherwise.", track_visibility='always')
    currency_list_price=fields.Float(related='product_id.currency_list_price', string='List price', store=False, digits=dp.get_precision('Product Price'))
    standard_price=fields.Float(compute='_get_standard_price', string='Standard price', store=False, digits=dp.get_precision('Product Price'))
    purchase_cost_price =fields.Float(compute='_get_purchase_cost_price', string='Purchase cost price', store=False, digits=dp.get_precision('Product Price'))
    margin_cr = fields.Float('Margin sur CR(%)', compute='_get_margin_cr', digits=dp.get_precision('Account'))
    margin_pv = fields.Float('Margin sur PV(%)', compute='_get_margin_pv', digits=dp.get_precision('Account'))
    categ_id = fields.Many2one('product.category', string='Product Category', ondelete='cascade', help="Specify a product category if this rule only applies to products belonging to this category or its children categories. Keep empty otherwise.", track_visibility='always')
    min_quantity = fields.Integer(string='Min. Quantity', required=True,
            help="For the rule to apply, bought/sold quantity must be greater\n" \
              "than or equal to the minimum quantity specified in this field.\n" \
              "Expressed in the default UoM of the product.", track_visibility='always', default=lambda *a: 0)
    sequence = fields.Integer(string='Sequence', required=True, help="Gives the order in which the pricelist items will be checked. The evaluation gives highest priority to lowest sequence and stops as soon as a matching item is found.", default=lambda *a: 5)

    base_pricelist_id = fields.Many2one('product.pricelist', string='Other Pricelist', track_visibility='always')
    price_surcharge = fields.Float(string='Price Surcharge', digits= dp.get_precision('Product Price'), help='Specify the fixed amount to add or substract(if negative) to the amount calculated with the discount.', track_visibility='onchange')
    price_discount = fields.Float(string='Price Discount', digits=(16,4), track_visibility='onchange', default=lambda *a: 0)
    price_round = fields.Float(string='Price Rounding', digits= dp.get_precision('Product Price'), help="Sets the price so that it is a multiple of this value.\n" \
              "Rounding is applied after the discount and before the surcharge.\n" \
              "To have prices that end in 9.99, set rounding 10, surcharge -0.01", track_visibility='always')
    price_min_margin = fields.Float(string='Min. Price Margin', digits= dp.get_precision('Product Price'), help='Specify the minimum amount of margin over the base price.', track_visibility='always')
    price_max_margin = fields.Float(string='Max. Price Margin', digits= dp.get_precision('Product Price'), help='Specify the maximum amount of margin over the base price.', track_visibility='always')

    @api.multi
    def button_dummy(self):
        return True

class product_pricelist_version(models.Model):
    _name = "product.pricelist.version"
    _inherit = ["product.pricelist.version","mail.thread"]
    
    @api.one
    def _get_item_message_ids(self):
        if self.id:
            model='product.pricelist.item'
            self._cr.execute("SELECT id FROM product_pricelist_item WHERE price_version_id = %s", (self.id,))
            rates_ids = [mess[0] for mess in self._cr.fetchall()]
            fol_obj = self.env['mail.message']
            self.message_item_ids = fol_obj.search([('model', '=', model), ('res_id', 'in', rates_ids), ('parent_id','!=',False)])

    message_item_ids = fields.One2many('mail.message', string='Price List Items', compute='_get_item_message_ids')
    
class sale_order_line(models.Model):
    _inherit = "sale.order.line"

    #old.api 
    def product_id_change(self, cr, uid, ids, pricelist, product, qty=0,
            uom=False, qty_uos=0, uos=False, name='', partner_id=False,
            lang=False, update_tax=True, date_order=False, packaging=False, fiscal_position=False, flag=False, context=None):

        def _create_parent_category_list(id, lst):
            if not id:
                return []
            parent = product_category_tree.get(id)
            if parent:
                lst.append(parent)
                return _create_parent_category_list(parent, lst)
            else:
                return lst
        # _create_parent_category_list
        
        
        change= super(sale_order_line, self).product_id_change(cr, uid, ids, pricelist, product, qty,
            uom, qty_uos, uos, name, partner_id,
            lang, update_tax, date_order, packaging, fiscal_position, flag, context)
            
        context = {'lang': lang, 'partner_id': partner_id}
        result=change['value']
        discount = 0.0
        product_discount=0.0
        pricelist_ids=[pricelist]
        products_by_qty_by_partner=[(product, qty, partner_id)]
        price_round=0.001
        date = context.get('date') or time.strftime('%Y-%m-%d')

        currency_obj = self.pool.get('res.currency')
        product_obj = self.pool.get('product.product')
        product_category_obj = self.pool.get('product.category')
        product_uom_obj = self.pool.get('product.uom')
        supplierinfo_obj = self.pool.get('product.supplierinfo')
        price_type_obj = self.pool.get('product.price.type')
        if product:
        # product.pricelist.version:
            if not pricelist_ids:
                pricelist_ids = self.pool.get('product.pricelist').search(cr, uid, [], context=context)

            pricelist_version_ids = self.pool.get('product.pricelist.version').search(cr, uid, [
                                                            ('pricelist_id', 'in', pricelist_ids),
                                                            '|',
                                                            ('date_start', '=', False),
                                                            ('date_start', '<=', date),
                                                            '|',
                                                            ('date_end', '=', False),
                                                            ('date_end', '>=', date),
                                                        ])

            if len(pricelist_ids) != len(pricelist_version_ids):
                raise except_orm(_('Warning!'), _("At least one pricelist has no active version !\nPlease create or activate one."))

            # product.product:
            product_ids = [i[0] for i in products_by_qty_by_partner]
            #products = dict([(item['id'], item) for item in product_obj.read(cr, uid, product_ids, ['categ_id', 'product_tmpl_id', 'uos_id', 'uom_id'])])
            products = product_obj.browse(cr, uid, product_ids, context=context)
            products_dict = dict([(item.id, item) for item in products])

            # product.category:
            product_category_ids = product_category_obj.search(cr, uid, [])
            product_categories = product_category_obj.read(cr, uid, product_category_ids, ['parent_id'])
            product_category_tree = dict([(item['id'], item['parent_id'][0]) for item in product_categories if item['parent_id']])

            results = {}
            for product_id, qty, partner in products_by_qty_by_partner:
                for pricelist_id in pricelist_ids:
                    price = False

                    tmpl_id = products_dict[product_id].product_tmpl_id and products_dict[product_id].product_tmpl_id.id or False

                    categ_id = products_dict[product_id].categ_id and products_dict[product_id].categ_id.id or False
                    categ_ids = _create_parent_category_list(categ_id, [categ_id])
                    if categ_ids:
                        categ_where = '(categ_id IN (' + ','.join(map(str, categ_ids)) + '))'
                    else:
                        categ_where = '(categ_id IS NULL)'

                    if partner:
                        partner_where = 'base <> -2 OR %s IN (SELECT name FROM product_supplierinfo WHERE product_id = %s) '
                        partner_args = (partner, tmpl_id)
                    else:
                        partner_where = 'base <> -2 '
                        partner_args = ()

                    cr.execute(
                        'SELECT i.*, pl.currency_id '
                        'FROM product_pricelist_item AS i, '
                            'product_pricelist_version AS v, product_pricelist AS pl '
                        'WHERE (product_tmpl_id IS NULL OR product_tmpl_id = %s) '
                            'AND (product_id IS NULL OR product_id = %s) '
                            'AND (' + categ_where + ' OR (categ_id IS NULL)) '
                            'AND (' + partner_where + ') '
                            'AND price_version_id = %s '
                            'AND (min_quantity IS NULL OR min_quantity <= %s) '
                            'AND i.price_version_id = v.id AND v.pricelist_id = pl.id '
                        'ORDER BY sequence',
                        (tmpl_id, product_id) + partner_args + (pricelist_version_ids[0], qty))
                    res1 = cr.dictfetchall()
                    for res in res1:
                        if res:
                            if res['base'] == -1:
                                if not res['base_pricelist_id']:
                                    price = 0.0
                                else:
                                    price_tmp = self.pool.get('product.pricelist').price_get(cr, uid,
                                            [res['base_pricelist_id']], product_id,
                                            qty, context=context)[res['base_pricelist_id']]
                                    ptype_src = self.pool.get('product.pricelist').browse(cr, uid, res['base_pricelist_id']).currency_id.id
                                    price = currency_obj.compute(cr, uid,
                                            ptype_src, res['currency_id'],
                                            price_tmp, round=False,
                                            context=context)
                            elif res['base'] == -2:
                                # this section could be improved by moving the queries outside the loop:
                                where = []
                                if partner:
                                    where = [('name', '=', partner) ]
                                sinfo = supplierinfo_obj.search(cr, uid,
                                        [('product_id', '=', tmpl_id)] + where)
                                price = 0.0
                                if sinfo:
                                    qty_in_product_uom = qty
                                    product_default_uom = product_obj.read(cr, uid, [product_id], ['uom_id'])[0]['uom_id'][0]
                                    supplier = supplierinfo_obj.browse(cr, uid, sinfo, context=context)[0]
                                    seller_uom = supplier.product_uom and supplier.product_uom.id or False
                                    if seller_uom and product_default_uom and product_default_uom != seller_uom:
                                        qty_in_product_uom = product_uom_obj._compute_qty(cr, uid, product_default_uom, qty, to_uom_id=seller_uom)
                                    cr.execute('SELECT * ' \
                                            'FROM pricelist_partnerinfo ' \
                                            'WHERE suppinfo_id IN %s' \
                                                'AND min_quantity <= %s ' \
                                            'ORDER BY min_quantity DESC LIMIT 1', (tuple(sinfo),qty_in_product_uom,))
                                    res2 = cr.dictfetchone()
                                    if res2:
                                        price = res2['price']
                            else:
                                price_type = price_type_obj.browse(cr, uid, int(res['base']))
                                price = currency_obj.compute(cr, uid,
                                        price_type.currency_id.id, res['currency_id'],
                                        product_obj.price_get(cr, uid, [product_id],
                                        price_type.field, context=context)[product_id], round=False, context=context)

                            if price is not False and res['visible_discount']:
                                product_discount=res['price_discount']
				if res['price_round']:
                                    price_round=res['price_round']
                                break

            if product_discount<0 and product_discount > -1:
                #si le prix afficher avant la remise éffacer sinon
                discount= -1 * (product_discount) * 100
 	        price_result=result['price_unit']/(1+product_discount)
                result['price_unit']=tools.float_round(price_result, precision_rounding=price_round)
            result['discount'] = discount
            if result['price_unit'] <= 0.001:
                raise except_orm(_('Eror!'), _("this product has a price equal to 0.0"))
        return change
