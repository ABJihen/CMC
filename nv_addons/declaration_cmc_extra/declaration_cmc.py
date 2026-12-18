#from openerp import models, exceptions,fields, osv, api, _
from openerp import models, fields, api, _
import logging

_logger = logging.getLogger(__name__)


        
class declaration(models.Model):
    _name = 'declaration'
    _inherit = ['declaration']
    
    num_titre= fields.Char('Num Titre',size=64)
    domiciliation= fields.Char('Domicialiation',size=64)
    
    
    
class account_invoice(models.Model):
    _name = "account.invoice"
    _inherit = "account.invoice"
    
    num_titre = fields.Char(related='declaration_id.num_titre', string='Titre',size=64)
    domiciliation= fields.Char(related='declaration_id.domiciliation', string='Domicialiation',size=64)
    

    
    

    