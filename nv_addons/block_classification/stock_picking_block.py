
# coding=utf-8
from openerp import tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _
from openerp.osv import expression,osv
import logging
_log = logging.getLogger(__name__)




class StockPicking(models.Model):
    _inherit = "stock.picking"

    classification_c5 = fields.Boolean(string='Autoriser Classification', required=False, track_visibility='onchange')
    
    
    


    @api.multi
    def action_autoriser_c5(self):
        for picking in self:
            if picking.partner_id.classification != 'c5':
                raise exceptions.except_orm(
                    _('Erreur !'),
                    _('L\'autorisation est seulement possible pour les partenaires ayant la classification C5.')
                )
            
            picking.write({'classification_c5': True})
        return True

        
    
    
    
    @api.multi        
    def check_limit(self):
        res=super(StockPicking, self).check_limit() 
        if self.partner_id.classification == 'c5' and not self.classification_c5:
            raise except_orm(_('Opération bloquée !!'), _('Vous ne pouvez pas confirmer cette sélection car le classement est C5,  !\nVérifiez auprès du directeur !'))
        return res




  
