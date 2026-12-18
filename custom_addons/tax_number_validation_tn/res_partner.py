# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
from openerp.osv import fields, osv
from openerp.exceptions import ValidationError

class res_partner(osv.osv):
    _inherit = 'res.partner'

    @api.constrains('tax_number')
    def _check_tax_number(self):
        for record in self:
            if record.tax_number and record.country_id.code == 'TN':
                if len(record.tax_number) != 13:
                    raise ValidationError(_("The tax number of a Tunisian partner must be 13 characters long."))
                else:
                    part1 = record.tax_number[:7]
                    part2 = record.tax_number[7:10]
                    part3 = record.tax_number[-3:]
                    if not part1.isdigit() or not part2.isalpha() or not part3.isdigit() or not part2.isupper():
                        raise ValidationError(_("The tax number of a Tunisian partner must match the following format: 7 digits + 3 uppercase letters + 3 digits"))

                    results = self.env['res.partner'].search([('tax_number', '=', record.tax_number)])
                    if len(results) > 1:
                        raise ValidationError(_("The tax number must be unique by partner."))


    @api.constrains('country_id')
    def _check_country(self):
        for record in self:
            if record.tax_number and record.country_id.code == 'TN':
                self._check_tax_number()
