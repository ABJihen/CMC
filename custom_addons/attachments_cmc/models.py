# -*- coding: utf-8 -*-

from openerp import models, fields, api

class ir_attachment(models.Model):
    _inherit = "ir.attachment"

    invoice_id = fields.Integer(string='Invoice', compute="_get_invoice_id", store=True)
    picking_id = fields.Integer(string='Picking', compute="_get_picking_id", store=True)

    @api.multi
    @api.depends('res_model', 'res_id')
    def _get_invoice_id(self):
        for record in self:
            record.invoice_id = record.res_id if record.res_model == 'account.invoice' else None

    @api.multi
    @api.depends('res_model', 'res_id')
    def _get_picking_id(self):
        for record in self:
            record.picking_id = record.res_id if record.res_model == 'stock.picking' else None


class account_invoice(models.Model):
    _inherit = "account.invoice"

    attachment_ids = fields.One2many('ir.attachment', 'invoice_id', string="Attachments")


class stock_picking(models.Model):
    _inherit = "stock.picking"

    attachment_ids = fields.One2many('ir.attachment', 'picking_id', string="Attachments")