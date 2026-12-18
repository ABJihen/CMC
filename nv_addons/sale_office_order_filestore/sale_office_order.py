# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models, fields, api, exceptions, _

import logging

_logger = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time


class ir_attachment(models.Model):
    _inherit = "ir.attachment"

    office_id = fields.Integer(string="Office", compute="_get_office_id", store=True)

    @api.multi
    @api.depends("res_model", "res_id")
    def _get_office_id(self):
        for record in self:
            record.office_id = (
                record.res_id if record.res_model == "sale.office.order" else None
            )


class sale_office_order(models.Model):
    _name = "sale.office.order"
    _inherit = ["sale.office.order"]

    attachment_id = fields.Many2many(
        "ir.attachment",
        "rel_office_attachment",
        "office_id",
        "attachment_id",
        string="Attachments",
    )
    '''attach_binary = fields.Binary(compute="get_binary_data", string="Down File")

    @api.multi
    @api.depends("attachment_id")
    def get_binary_data(self):
        for record in self:
            if self.attachment_id:
                self.attach_binary = self.attachment_id.datas'''

    @api.multi
    def emp_system_save(self):
        if len(self.attachment_id) > 0:
            view = self.env.ref('sale_office_order_filestore.view_save_file_wizard')
            wiz = self.env['save.file.wizard'].create({'attachment_id': self.attachment_id.id})
            # TDE FIXME: a return in a loop, what a good idea. Really.
            return {
                'name': _('Save File'),
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'save.file.wizard',
                'views': [(view.id, 'form')],
                'view_id': view.id,
                'target': 'new',
                'res_id': wiz.id,
                'context': self.env.context,
            }
        else:
            raise except_orm(_('Warning!'), _('No file saved.'))
        '''base_url = self.env["ir.config_parameter"].get_param("attach.url")
        for rec in self:

            if rec.attachment_id:
                _logger.info("********")
                _logger.info(
                    "URL: %s",
                    base_url
                    + "/web/binary/saveas?model=ir.attachment&field=datas&filename_field=datas_fname&id="
                    + str(rec.attachment_id.id),
                )
                return {
                    "type": "ir.actions.act_url",
                    "url": base_url
                    + "/web/binary/saveas?model=ir.attachment&field=datas&filename_field=datas_fname&id="
                    + str(rec.attachment_id.id),
                    "target": "new",
                }'''

    @api.multi
    def migrate(self):
        search = [("data_file", "!=", False), ("attachment_id", "=", False)]
        offices = self.env["sale.office.order"].search(search, limit=1000)
        for office in offices:
            res_id = self.env["ir.attachment"].create(
                {
                    "name": office.filename,
                    "datas": office.data_file,
                    "datas_fname": office.filename,
                    "type": "binary",
                    "res_model": "sale.office.order",
                }
            )
            office.attachment_id = [(4, res_id.id)]
