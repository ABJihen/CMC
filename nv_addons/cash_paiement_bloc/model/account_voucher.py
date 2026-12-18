from openerp import models, api
from openerp.osv import fields, osv
from openerp.tools.translate import _
from openerp import fields as fields2
import datetime
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)





class account_voucher(osv.osv):
    _inherit = "account.voucher"
    

    def onchange_journal_update(self, cr, uid, ids, journal_id, line_ids, tax_id, partner_id, date, amount, ttype, company_id, context=None):
        journal_pool = self.pool.get('account.journal')
        partner_pool = self.pool.get('res.partner')
        
        journal = journal_pool.browse(cr, uid, journal_id, context=context)
        partner = partner_pool.browse(cr, uid, partner_id, context=context)
        
        if ttype in ('sale', 'receipt'):
            if partner.resident=='N' and (journal.type== 'cash' or journal.default_credit_account_id.type == 'liquidity' or journal.default_debit_account_id.type =='liquidity'):
                raise osv.except_osv(_('Error!'), _('A  non resident client c''ant do an cash paiement.'))
        
        return self.onchange_journal(cr, uid, ids, journal_id, line_ids, tax_id, partner_id, date, amount, ttype, company_id, context)

