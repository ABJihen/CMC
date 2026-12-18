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

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp



class report_titre_attach(models.Model):
    _name = "report.titre.attach"
    _description = "Report Titre Attach"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    partner_id = fields.Many2one('res.partner')
    titre_id = fields.Many2one('transit.titre')
    resident = fields.Selection([('R', 'Resident'), ('N', 'Non Resident')], 'Resident',readonly=True)
    cx5_file = fields.Boolean('CX5')
    vert_file = fields.Boolean('Vert')
    titre_file = fields.Boolean('Titre')
    declaration_file = fields.Boolean('Declaration')
      
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_titre_attach')
        cr.execute("""
            CREATE OR REPLACE view report_titre_attach AS (
                SELECT 
                    MIN(a.id) AS id,
                    a.id AS titre_id,
                    a.domicilation_date AS date,
                    a.partner_id AS partner_id,
                    a.resident AS resident,
                    a.cx5_file AS cx5_file,
                    a.vert_file AS vert_file,
                    a.titre_file AS titre_file,
                    a.declaration_file AS declaration_file,
                    to_char(date_trunc('day', a.domicilation_date), 'YYYY') AS year,
                    to_char(date_trunc('day', a.domicilation_date), 'MM') AS month,
                    to_char(date_trunc('day',a.domicilation_date), 'YYYY-MM-DD') AS day
                FROM transit_titre a
                WHERE a.state NOT IN ('cancelled')
                
                GROUP BY 
                    a.id,
                    a.domicilation_date,
                    a.partner_id,
                    a.resident

               )
        """)


