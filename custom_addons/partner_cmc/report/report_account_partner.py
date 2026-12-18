# -*- coding: utf-8 -*-

import time
from openerp import models,fields, api, _


class ReportAccountPartner(models.AbstractModel):
    _name = 'report.partner_cmc.report_account_partner'

    @api.model
    def render_html(self, docids, data=None):
        self.model = self.env.context.get('active_model')
        docs = self.env[self.model].browse(self.env.context.get('active_ids', []))


        docargs = {
            'doc_ids': self.ids,
            'doc_model': self.model,
            'data': data['form'],
            'docs': docs,
            'time': time,

        }
        return self.env['report'].render('partner_cmc.report_account_partner', docargs)
