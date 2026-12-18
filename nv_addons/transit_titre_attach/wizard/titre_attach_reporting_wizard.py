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
from openerp import models, tools, fields, api, _
from openerp.tools.translate import _
import logging
_logger = logging.getLogger(__name__)



class report_titre_attach_wizard(models.TransientModel):
    _name = 'report.titre.attach.wizard'
    _description = 'Report Titre Attach Wizard'
    
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To', default= time.strftime('%Y-12-31'))
    resident = fields.Selection([('R', 'Resident'), ('N', 'Non Resident')], 'Resident')
    attachments = fields.Selection([('wa', 'Without Attach'), ('ac', 'Attach Complete'), ('ai', 'Attach Incomplete')], 'Attachments')
    
    
    @api.multi
    def action_open_window(self):
       
                       
        domain = []
        if (self.attachments):
            _logger.info('*** DOMAIN **** %s', self.attachments )
            if (self.attachments=='wa'):
                domain=[('cx5_file','=',False),('vert_file','=',False),('titre_file','=',False),('declaration_file','=',False)]
            if (self.attachments=='ac'):
                domain=[('cx5_file','=',True),('vert_file','=',True),('titre_file','=',True),('declaration_file','=',True)]
            if (self.attachments=='ai'):
                domain=[('cx5_file','=',False),('vert_file','=',False),('titre_file','=',False),('declaration_file','=',False)]
                '''domain=["|",
                             ("cx5_file","=",True),
                             ("vert_file","=",False),
                             ("titre_file","=",False),
                             ("declaration_file","=",False),
                           "&","&","&",
                             ("cx5_file","=",False),
                             ("vert_file","=",True),
                             ("titre_file","=",False),
                             ("declaration_file","=",False)
                             ]'''
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date))
        if (self.resident):
            domain.append(('resident','=',self.resident))
                                            
        _logger.info('*** DOMAIN **** %s', domain )    
        return {
            'name': _('Report Titre Attach'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'report.titre.attach',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
            
        }

