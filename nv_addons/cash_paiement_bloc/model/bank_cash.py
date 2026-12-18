from openerp import models, api
from openerp.osv import fields, osv
from openerp.tools.translate import _
from openerp import fields as fields2
import datetime
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)





'''class account_bank_statement_line(osv.osv):
    _inherit = "account.bank.statement.line"
    

    @api.one
    @api.onchange('partner_id')
    def change_partner(self):
        _logger.info('self: %s', self.env.context.get('active_ids', []))
        if self.partner_id.resident=='N':
            raise osv.except_osv(_('Error!'), _('A  non resident client c''ant do an cash paiement.'))'''

class account_bank_statement(osv.osv):
    _inherit = "account.bank.statement"
    

    
    
    def write(self, cr, uid, ids, vals, context=None):
        #_logger.info('write')
        env = api.Environment(cr, uid, context={})
        for statement in self.browse(cr, uid, ids, context=context):        
            lines=env['account.bank.statement.line'].search([('statement_id', '=', statement.id)])           
            #_logger.info('num: %s',lines)
            for line in lines:
                if line.partner_id.resident=='N':
                    raise osv.except_osv(_('Error!'), _('A  non resident client c''ant do an cash paiement.'))
            #_logger.info('vals: %s',vals)
        return super(account_bank_statement, self).write(cr, uid, ids, vals, context=context)
        
        
