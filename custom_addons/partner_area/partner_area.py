# -*- coding: utf-8 -*-
from openerp import api, fields, models, _


class partner_area(models.Model):
    _name = 'res.partner.area'
    _description = 'Area'

    name= fields.Char(string='Name', required=True)




class res_partner(models.Model):
    _inherit = "res.partner"


    area_id= fields.Many2one('res.partner.area', string='Area')


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
