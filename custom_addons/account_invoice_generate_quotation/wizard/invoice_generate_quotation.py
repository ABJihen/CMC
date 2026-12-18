# -*- coding: utf-8 -*-

import datetime
import time
from openerp import models, fields, api, _
from operator import attrgetter
from openerp.osv import expression,osv
from openerp.exceptions import Warning

class invoice_generate_quotation(models.TransientModel):
    _name = "invoice.generate.quotation"

    partner_id = fields.Many2one('res.partner', 'Customer', required=True, domain="[('customer','=',True)]")
    
    @api.multi
    def generate_quotation(self):
        invoice = self.env['account.invoice'].browse(self._context.get('active_id'))

        sale_orders = self.env['sale.order'].search([['partner_id','=',self.partner_id.id], ['client_order_ref', '=', invoice.number]])
        if sale_orders:
            raise osv.except_osv(_('Error!'),_('There is an existing quotation or sale order for this invoice.'))
            
        warehouses = invoice.env['stock.warehouse'].search([('company_id', '=', invoice.company_id.id)])
        if not warehouses.ids:
            raise except_orm(_('Invalid action !'), _('You cannot create quotation because you not have a warehouse!'))

        invoice_lines = self.env['account.invoice.line'].search_read([('invoice_id', '=', self._context.get('active_id'))], ['product_id'])
        products_without_sale_price = ""
        for invoice_line in invoice_lines:
            product = self.env['product.product'].browse(invoice_line['product_id'][0])
            if product.type != 'service':
                price = self.pool.get('product.pricelist').price_get(self._cr, self._uid, [self.partner_id.property_product_pricelist.id], product.id, 1.0, self.partner_id.id, {'lang': self.partner_id.lang, 'partner_id': self.partner_id.id})[self.partner_id.property_product_pricelist.id]
                if price == 0:
                    products_without_sale_price = products_without_sale_price+"["+product.default_code+"] "+product.name+"\n"

        if products_without_sale_price != "":
            raise osv.except_osv(_('Product(s) without sale price!'),_(products_without_sale_price))

        try:
                sale_order_id = self.env['sale.order'].create({
                    'partner_id': self.partner_id.id,
                    'company_id': invoice.company_id.id,
                    'date_order': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    'client_order_ref': invoice.number,
                    'warehouse_id': warehouses[0].id,
                    'pricelist_id': self.partner_id.property_product_pricelist.id,
                    'picking_policy': 'direct',
                    'order_policy': 'picking',
                    'state': 'draft',
                })

                for line in sorted(invoice.invoice_line, key=attrgetter('id')):
                    if line.product_id.type != 'service':
                        qty_uos = self.env['product.uom']._compute_qty_obj(line.uos_id, line.quantity, line.product_id.uom_id)

                        defaults = self.pool.get('sale.order.line').product_id_change(self._cr, self._uid, [], sale_order_id.pricelist_id.id, line.product_id.id,
                            partner_id=sale_order_id.partner_id.id,
                            date_order=sale_order_id.date_order,
                        )['value']

                        self.env['sale.order.line'].create({
                            'order_id': sale_order_id.id,
                            'company_id': invoice.company_id.id,
                            'order_partner_id': self.partner_id.id,
                            'name': defaults['name'],                        
                            'product_id': line.product_id.id,
                            'product_uom_qty': qty_uos,
                            'product_uom': line.product_id.uom_id.id,
                            'price_unit': defaults['price_unit'],
                            'discount': defaults['discount'],
                            'delay': line.product_id.sale_delay,
                            'state': 'draft',
                        })

                return {
                    'view_type': 'form',
                    'view_mode': 'form',
                    'res_model': 'sale.order',
                    'target': 'current',
                    'res_id': sale_order_id.id,
                    'type': 'ir.actions.act_window'
                }
        except Exception, e:
            raise Warning( _("Unable to create quotation. 'Error: %s'") % e)