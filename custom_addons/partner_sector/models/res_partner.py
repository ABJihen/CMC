# -*- coding: utf-8 -*-
# © 2015 Antiun Ingenieria S.L. - Javier Iniesta
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from openerp import models, fields, api, exceptions, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    sector_id = fields.Many2one(comodel_name='res.partner.sector',
                                string='Main Sector')
