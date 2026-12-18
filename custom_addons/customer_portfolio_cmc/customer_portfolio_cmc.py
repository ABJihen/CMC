# -*- coding: utf-8 -*-

import time
from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp

class receipt_book(models.Model):
   
    _name = 'receipt.book'
    _inherit = ['mail.thread']

    @api.multi
    def onchange_seq_number(self, seq_number):
        return {'value': {'seq_number_copy': seq_number}}    
    
    @api.one
    @api.depends('number_start')
    def _convert_number_start(self):
        self.number_start_int = int(self.number_start)

    @api.one
    @api.depends('number_end')
    def _convert_number_end(self):  
        self.number_end_int = int(self.number_end)

    def _get_last_date(self):
        sql_querry="""Select max(date) from receipt_book_line where receipt_book_id=%s"""
        self._cr.execute(sql_querry, (self.id,))
        self.last_date=self._cr.fetchone()[0]
      
    seq_number = fields.Char(string='Number Book', default=lambda self: self.env['ir.sequence'].get('seq.number.book'))
    seq_number_copy = fields.Char(string='Book Number', related='seq_number', store=False)
    number_start = fields.Char(string='Start Number')
    number_end = fields.Char(string='End Number')
    last_date= fields.Date(compute='_get_last_date', string='date', store=False)
    number_start_int = fields.Integer(string="Number Start", compute='_convert_number_start', readonly=True, store=True)
    number_end_int = fields.Integer(string='Number End', compute='_convert_number_end', readonly=True, store=True)
    reception_date =  fields.Date(string='Date de reception')
    circulation_date =  fields.Date(string='Date de mise en circulation')

    partner_id = fields.Many2one('res.partner', string='Name of deliverer', readonly=True, states={'coffre': [('readonly', False)]})
    comment = fields.Text(string='Comment')
    state = fields.Selection([('draft', 'Draft'), ('coffre', 'En coffre'),('assigned', 'Assigned'), ('cleared', 'Cleared'), ('cancel', 'Cancel'),], string='Status', readonly=True, select=True, default='draft')
    receipt_book_line_ids = fields.One2many('receipt.book.line', 'receipt_book_id', string='Receipt Book Lines',  copy=False)
    _sql_constraints = [('uniq_seq_number', 'unique(seq_number)', 'This seq_number is number already registered!'),('uniq_number_start', 'unique(number_start)', 'This number_start is number already registered!'),('uniq_number_end', 'unique(number_end)', 'This number_end is number already registered!')]

    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            seq_number = d.get('seq_number','')
            if seq_number:
                name = '%s' % (seq_number)
            return (d['id'], name)

        result = []
        for book in self.browse(cr, user, ids, context=context):
            mydict = {
		'id': book.id,
		'seq_number': book.seq_number,
		}
        result.append(_name_get(mydict))
        return result        
                
    @api.multi 
    def action_assigned(self):
        """ Changes voucher state to assigned.
        @return: True
        """
        receipt_book=self.search([('partner_id','=',self.partner_id.id),('state', '=', 'assigned')])
        if not self.partner_id:
            raise except_orm(_('Warning'), _('Choosing before Name of deliverer'))
        if receipt_book:
            raise except_orm(_('This name of deliverer already exist in receipt book where state is assigned:'), _(receipt_book[0].seq_number))
        self.write({'state': 'assigned'})
        return True

    @api.multi         
    def action_cleared(self):
        """ Changes book state to cleared.
        @return: True
        """
        message = ""
        res=True
        for i in range(int(self.number_start),int(self.number_end)+1):  
            voucher = self.env['account.voucher'].search([('receipt_number','=',i)])
            cash = self.env['account.bank.statement.line'].search([('receipt_number','=',i)])
            receipt = self.env['receipt.book.line'].search([('receipt_book_number','=',i), ('canceled', '=', True)])
            if not voucher and not cash and not receipt:
                res = False
                message=message+str(i)+","+" "
        if not res:
            raise except_orm(_('This receipt number is not found:'), _(message))
        self.write({'state': 'cleared'})
        return res

        
    @api.multi         
    def action_forced_cleared(self):
        """ Changes book state to cleared.
        @return: True
        """
        self.write({'state': 'cleared'})
        return True

    @api.multi         
    def action_cancel(self):
        """ Changes book state to cancel.
        @return: True
        """
        self.write({'state': 'cancel'})
        return True

    @api.multi         
    def action_open(self):
        """ Changes book state to assigned.
        @return: True
        """
        self.write({'state': 'assigned'})
        return True


    @api.multi
    def receipt_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'customer_portfolio_cmc.report_receipt')

    @api.multi
    def action_generate(self):
        i = self.number_start_int
        while i <= self.number_end_int:
            bc = self.env['receipt.book.line'].search([('receipt_book_id', '=', self.id), ('receipt_book_number', '=', i)])
            if not bc:
                vals = {
                    'receipt_book_id': self.id,
                    'receipt_book_number': i,
                }
                self.env['receipt.book.line'].create(vals)
            i = i+1
        if self.state == 'draft':
            self.write({'state': 'coffre'})

class receipt_book_line(models.Model):

    _name = 'receipt.book.line'
    _inherit = ['mail.thread']

    date =  fields.Date(string='Date')
    receipt_book_id= fields.Many2one("receipt.book", string='Receipt Book',)
    receipt_book_number=fields.Char(string="Receipt Number", required=True)
    object= fields.Char(string="Object")
    paiement_mode= fields.Char(string="Paiement Mode")
    partner_id=fields.Many2one("res.partner", string='Partner',)
    amount= fields.Float(string="Amount", digits=dp.get_precision('Account'))
    observ= fields.Char(string="Observation")
    canceled = fields.Boolean("Canceled")


class bank_check_transmit(models.Model):
    _inherit = 'bank.check.transmit'

    voucher_ids = fields.One2many('account.voucher', 'bank_check_transmit_id', string='Voucher')


class account_voucher(models.Model):

    _inherit = "account.voucher"
    _name = "account.voucher"
  
    @api.one    
    def _get_receipt_book(self):
        book=self.env['receipt.book'].search([('number_start_int','<=',self.receipt_number), ('number_end_int', '>=', self.receipt_number)])
        self.receipt_book= book.id

    @api.one
    @api.depends('amount','currency_id','date')
    def _cal_amount(self):
        from_currency = self.company_id.currency_id.with_context(date=self.date)
        self.cc_amount = from_currency.compute_sale_conversion(self.amount, self.currency_id)

    @api.one
    @api.depends('receipt_number')
    def _get_name_deliverer(self):
        book = self.env['receipt.book'].search(
            [('number_start_int', '<=', self.receipt_number), ('number_end_int', '>=', self.receipt_number)])
        self.name_deliverer = book.partner_id.name



    def _make_journal_search(self, cr, uid, ttype, context=None):
        journal_pool = self.pool.get('account.journal')
        return journal_pool.search(cr, uid, [('type', '=', ttype),('display_paiement','=',True)], limit=1)


    @api.one
    @api.depends('move_ids')
    def _get_move_line_by_relation(self):
        if(self.reference):
            move_line=self.env['account.move.line'].search([('ref','=',self.reference),('move_id','!=',self.move_id.id),('partner_id','=',self.partner_id.id)])
            self.move_line_ids=move_line


    @api.one
    @api.depends('amount','currency_id','date','state')
    def _cal_company_currency_amount(self):
        for line in self.move_ids:
            if line.account_id.id == self.journal_id.default_debit_account_id.id:
                self.company_currency_amount = line.debit
            elif line.account_id.id == self.journal_id.default_credit_account_id.id:
                self.company_currency_amount = line.credit

    @api.one
    @api.depends('move_ids')
    def _get_status_check(self):
        if self.state=="posted":
            for move in self.move_line_ids:
                if not move.reconcile_id:
                    if move.journal_id.name == 'Banque':
                        self.status_check='Paye'
                    elif move.journal_id.name == 'IMPAYE CHEQUE':
                        self.status_check='ImPaye'
    @api.one
    def _get_writeoff_amount(self):
        return self._get_writeoff_amount()

    receipt_number = fields.Integer(string='Number of Receipt', size=6, readonly=True, states={'draft': [('readonly', False)]})
    receipt_book = fields.Many2one('receipt.book', compute='_get_receipt_book', string='Receipt Book', store=False)
    name_transmitter = fields.Char(string='Name Transmitter', size=20, readonly=True, states={'draft': [('readonly', False)]})
    name_deliverer = fields.Char(string='Name of deliverer', size=20, store=True, compute='_get_name_deliverer')
    due_date = fields.Date(string='Due Date', readonly=True, states={'draft': [('readonly', False)]}) 
    payment_slip_ids = fields.Many2many('payment.slip', 'payment_slip_rel', 'payment_slip_id', 'voucher_id', string='Account Voucher', readonly=True)
    bank_transmitter = fields.Many2one('res.bank', string='Bank', readonly=True, states={'draft': [('readonly', False)]})
    code = fields.Char(string='Code', related='journal_id.code', relation='account.journal', readonly=1, store=True)
    reference = fields.Char(readonly=False)
    date_due = fields.Date(readonly=False)
    state = fields.Selection(
            [('draft','Draft'),
             ('cancel','Cancelled'),
             ('proforma','Pro-forma'),
             ('confirmed','Confirmed'),
             ('posted','Posted'),
             ('unpaid','Unpaid'),
             ('returned','Returned'),
             ('replaced','Replaced')
            ], 'Status', readonly=True, size=32, track_visibility='onchange',
            help=' * The \'Draft\' status is used when a user is encoding a new and unconfirmed Voucher. \
                        \n* The \'Pro-forma\' when voucher is in Pro-forma status,voucher does not have an voucher number. \
                        \n* The \'Posted\' status is used when user create voucher,a voucher number is generated and voucher entries are created in account \
                        \n* The \'Cancelled\' status is used when user cancel voucher.')
    date_unpaid = fields.Date(string='Date unpaid')
    company_currency_id = fields.Many2one(string='Company Currency', related='company_id.currency_id', relation='res.currency', readonly=1, store=True)
    cc_amount = fields.Float(string='CC Amount', compute='_cal_amount', digits=dp.get_precision('Account'), store=True)
    company_currency_amount = fields.Float(string='Company Currency Amount', compute='_cal_company_currency_amount', digits=dp.get_precision('Account'), store=True)
    journal_bill_id = fields.Many2one('account.journal', string='Journal Bill')
    bill_ok = fields.Boolean(string='Bill ok', default=0)
    discount_bill_ok = fields.Boolean('Discount bill ok', default=0)
    discount_due_bill_ok = fields.Boolean('Discount bill ok', default=0)
    state_bill = fields.Selection(
            [('paid','Paid Bill'),
             ('unpaid','Unpaid Bill'),
             ('discount','Discount Bill'),
             ('paid_discount','Paid After Discount'),
             ('unpaid_discount','Unpaid After Discount')
            ], 'Status Bill', readonly=True, size=32)

    bank_check_transmit_id = fields.Many2one('bank.check.transmit', string='Check number')
    move_line_ids = fields.One2many('account.move.line', compute="_get_move_line_by_relation")
    status_check= fields.Char('Statut cheque', compute="_get_status_check", store="True")
    writeoff_amount= fields.Float(digits=dp.get_precision('Account'))

    @api.multi
    def onchange_check_number(self, bank_check_transmit_id=False):
        if bank_check_transmit_id:
            check = self.env['bank.check.transmit'].browse(bank_check_transmit_id)
            journal = self.env['account.journal'].search([('code','like','CHAV')])
            journal_id=False
            if journal:
                journal_id=journal.id
            return {
                'value': {
                    'partner_id': check.partner_id.id or False,
                    'amount': check.check_amount,
                    'journal_id':journal_id,
                    'reference':check.check_number,
                }
            }
        return {}


    def onchange_partner_id(self, cr, uid, ids, partner_id, journal_id, amount, currency_id, ttype, date, context=None):
        result = super(account_voucher, self).onchange_partner_id(cr, uid, ids, partner_id, journal_id, amount, currency_id, ttype, date)
        if not result:
            result = {'value': {'account_id': False}}
        if partner_id:
            partner = self.pool.get('res.partner').browse(cr, uid, partner_id, context=context)
            result['value'].update({'name_transmitter' : partner.name})
        return result



    @api.multi
    def proforma_voucher(self):
        warning=""
        book_cleared=self.env['receipt.book'].search([('number_start_int','<=',self.receipt_number), ('number_end_int', '>=', self.receipt_number), ('state', '=', 'cleared')])
        book=self.env['receipt.book'].search([('number_start_int','<=',self.receipt_number), ('number_end_int', '>=', self.receipt_number), ('state', '=', 'assigned')])
        account=self.env['account.voucher'].search([('receipt_number','=',self.receipt_number),('id','!=',self.id)])
        account_state_line = self.env['account.bank.statement.line'].search(
            [('receipt_number', '=', self.receipt_number)])
        if self.code in ('CH', 'CHAV','CHAVE','T180', 'T150', 'T120', 'T30', 'T45', 'T60', 'T90', 'TAV', 'AVAL', 'TREUR') and self.type == 'receipt':
            if self.receipt_number:
                if not book:
                    raise except_orm(_('This receipt number is not found in receipt book'), _(warning))
                    return False
                if book_cleared:
                    raise except_orm(_('This receipt number already exist in receipt book where state is cleared'), _(book_cleared.seq_number))
                    return False
                if account:
                    raise except_orm(_('This receipt number already exist in other customer payment'), _(account[0].number))
                    return False
                if account_state_line:
                    raise except_orm(_('This receipt number already exist in cash payment'), _(account[0].number))
                    return False
            else:
                raise except_orm(_('This receipt number is not found in receipt book'), _(warning))
                return False
        self.action_move_line_create()
        return True



    @api.multi
    def action_paid_voucher(self):
        '''
        Confirm the vouchers given in ids and create the journal entries for each of them
        '''
        move_line_pool = self.env['account.move.line']
        move_pool = self.env['account.move']
        journal_banque_id=560
        journal_banque=self.env['account.journal'].browse(journal_banque_id)
        move_line_pairs_to_reconcile = []
        for line in self.move_ids:
            if line.account_id.id == self.journal_id.default_debit_account_id.id:
                if line.reconcile_id:
                    raise except_orm(_('Error'), _('A selected move line was already reconciled.'))
                #Create the move
                move = move_pool.create( move_pool.account_move_prepare(journal_banque.id,False,self.reference))
                # Create the account move line.
                move_line1=move_line_pool.create({
                        'move_id': move.id,
                        'name': journal_banque.name,
                        'date': move.date,
                        'ref': self.reference,
                        'partner_id': self.partner_id.id,
                        'journal_id': journal_banque.id,
                        'period_id': move.period_id.id,
                        'account_id': journal_banque.default_debit_account_id.id,
                        'company_id': line.company_id.id,
                        'debit': line.debit,
                        'credit': 0.0
                        })
                move_line_new=move_line_pool.create({
                        'move_id': move.id,
                        'name': journal_banque.name,
                        'date': move.date,
                        'ref':self.reference,
                        'partner_id': self.partner_id.id,
                        'journal_id': journal_banque.id,
                        'period_id': move.period_id.id,
                        'account_id': line.account_id.id,
                        'company_id': line.company_id.id,
                        'debit': 0.0,
                        'credit': line.debit

                        })

                move_line_pairs_to_reconcile.append([move_line_new.id, line.id])

        # Reconcile
        if move_line_pairs_to_reconcile:
            for pair in move_line_pairs_to_reconcile:
                self.pool.get('account.move.line').reconcile(self._cr, self._uid, pair)
        # We payed_bill the voucher
        #self.write({'date_unpaid': move.date})
        for move in self.move_line_ids:
            if not move.reconcile_id:
                if move.journal_id.name == 'Banque':
                    self.status_check='Paye'
                elif move.journal_id.name == 'IMPAYE CHEQUE':
                    self.status_check='ImPaye'
        return True



    @api.multi
    def action_paid__vendor_voucher(self):
        '''
        Confirm the vouchers given in ids and create the journal entries for each of them
        '''
        move_line_pool = self.env['account.move.line']
        move_pool = self.env['account.move']
        journal_banque_id=560
        journal_banque=self.env['account.journal'].browse(journal_banque_id)
        move_line_pairs_to_reconcile = []
        for line in self.move_ids:
            if line.account_id.id == self.journal_id.default_credit_account_id.id:
                if line.reconcile_id:
                    raise except_orm(_('Error'), _('A selected move line was already reconciled.'))
                #Create the move
                move = move_pool.create( move_pool.account_move_prepare(journal_banque.id,False,self.reference))
                # Create the account move line.
                move_line1=move_line_pool.create({
                        'move_id': move.id,
                        'name': journal_banque.name,
                        'date': move.date,
                        'ref': self.reference,
                        'partner_id': self.partner_id.id,
                        'journal_id': journal_banque.id,
                        'period_id': move.period_id.id,
                        'account_id': journal_banque.default_credit_account_id.id,
                        'company_id': line.company_id.id,
                        'credit': line.credit,
                        'debit': 0.0
                        })
                move_line_new=move_line_pool.create({
                        'move_id': move.id,
                        'name': journal_banque.name,
                        'date': move.date,
                        'ref':self.reference,
                        'partner_id': self.partner_id.id,
                        'journal_id': journal_banque.id,
                        'period_id': move.period_id.id,
                        'account_id': line.account_id.id,
                        'company_id': line.company_id.id,
                        'credit': 0.0,
                        'debit': line.credit

                        })

                move_line_pairs_to_reconcile.append([move_line_new.id, line.id])

        # Reconcile
        if move_line_pairs_to_reconcile:
            for pair in move_line_pairs_to_reconcile:
                self.pool.get('account.move.line').reconcile(self._cr, self._uid, pair)
        # We payed_bill the voucher
        #self.write({'date_unpaid': move.date})
        for move in self.move_line_ids:
            if not move.reconcile_id:
                if move.journal_id.name == 'Banque':
                    self.status_check='Paye'
                elif move.journal_id.name == 'IMPAYE CHEQUE':
                    self.status_check='ImPaye'
        return True






    @api.multi
    def action_unpaid_voucher(self):
        '''
        Confirm the vouchers given in ids and create the journal entries for each of them
        '''
        move_line_pool = self.env['account.move.line']
        move_pool = self.env['account.move']
        unpaid_journal=self.journal_id.unpaid_journal_id
        move_line_pairs_to_reconcile = []
        if unpaid_journal:
            for line in self.move_ids:
                if line.account_id.id == self.journal_id.default_debit_account_id.id:
                    if line.reconcile_id:
                        raise except_orm(_('Error'), _('A selected move line was already reconciled.'))
                    #Create the move
                    move = move_pool.create( move_pool.account_move_prepare(unpaid_journal.id,False,self.reference))
                    # Create the account move line.
                    move_line1=move_line_pool.create({
                            'move_id': move.id,
                            'name': unpaid_journal.name,
                            'date': move.date,
                            'ref': self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': unpaid_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': unpaid_journal.default_debit_account_id.id,
                            'company_id': line.company_id.id,
                            'debit': line.debit,
                            'credit': 0.0
                            })
                    move_line_new=move_line_pool.create({
                            'move_id': move.id,
                            'name': unpaid_journal.name,
                            'date': move.date,
                            'ref':self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': unpaid_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': line.account_id.id,
                            'company_id': line.company_id.id,
                            'debit': 0.0,
                            'credit': line.debit

                            })

                    move_line_pairs_to_reconcile.append([move_line_new.id, line.id])

            # Reconcile
            if move_line_pairs_to_reconcile:
                for pair in move_line_pairs_to_reconcile:
                    self.pool.get('account.move.line').reconcile(self._cr, self._uid, pair)
            # We payed_bill the voucher
            #self.write({'date_unpaid': move.date})
        else:
            raise except_orm(_('Error'), _('Missed journal unpaid.'))

        for move in self.move_line_ids:
            if not move.reconcile_id:
                if move.journal_id.name == 'Banque':
                    self.status_check='Paye'
                elif move.journal_id.name == 'IMPAYE CHEQUE':
                    self.status_check='ImPaye'
        return True

    @api.multi
    def action_discount_voucher(self):
        '''
        Confirm the vouchers given in ids and create the journal entries for each of them
        '''
        move_line_pool = self.env['account.move.line']
        move_pool = self.env['account.move']
        discount_journal=self.journal_id.discount_journal_id
        move_line_pairs_to_reconcile = []
        if discount_journal:
            for line in self.move_ids:
                if line.account_id.id == self.journal_id.default_debit_account_id.id:
                    if line.reconcile_id:
                        raise except_orm(_('Error'), _('Already discounted.'))
                    #Create the move
                    move = move_pool.create( move_pool.account_move_prepare(discount_journal.id,False,self.reference))
                    # Create the account move line.
                    move_line1=move_line_pool.create({
                            'move_id': move.id,
                            'name': discount_journal.name,
                            'date': move.date,
                            'ref': self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': discount_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': discount_journal.default_debit_account_id.id,
                            'company_id': line.company_id.id,
                            'debit': line.debit,
                            'credit': 0.0
                            })
                    move_line_new=move_line_pool.create({
                            'move_id': move.id,
                            'name': discount_journal.name,
                            'date': move.date,
                            'ref':self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': discount_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': line.account_id.id,
                            'company_id': line.company_id.id,
                            'debit': 0.0,
                            'credit': line.debit

                            })

                    move_line_pairs_to_reconcile.append([move_line_new.id, line.id])

            # Reconcile
            if move_line_pairs_to_reconcile:
                for pair in move_line_pairs_to_reconcile:
                    self.pool.get('account.move.line').reconcile(self._cr, self._uid, pair)
            # We payed_bill the voucher
            #self.write({'date_unpaid': move.date})
        else:
            raise except_orm(_('Error'), _('Missed journal discount.'))
        return True

    @api.multi
    def action_unpaid_discount_voucher(self):
        '''
        Confirm the vouchers given in ids and create the journal entries for each of them
        '''
        move_line_pool = self.env['account.move.line']
        move_pool = self.env['account.move']
        unpaid_journal=self.journal_id.unpaid_journal_id
        discount_journal=self.journal_id.discount_journal_id
        move_line_pairs_to_reconcile = []
        if self.reference:
            if unpaid_journal and discount_journal:
                move_escompte=self.env['account.move.line'].search([('ref','=',self.reference),('account_id','=',discount_journal.default_debit_account_id.id)])
                if len(move_escompte)==1:
                    if move_escompte.reconcile_id:
                        raise except_orm(_('Error'), _('A selected move line was already reconciled.'))
                    #Create the move
                    move = move_pool.create( move_pool.account_move_prepare(unpaid_journal.id,False,self.reference))
                    # Create the account move line.
                    move_line1=move_line_pool.create({
                            'move_id': move.id,
                            'name': unpaid_journal.name,
                            'date': move.date,
                            'ref': self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': unpaid_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': unpaid_journal.default_debit_account_id.id,
                            'company_id': move_escompte.company_id.id,
                            'debit': move_escompte.debit,
                            'credit': 0.0
                            })
                    move_line_new=move_line_pool.create({
                            'move_id': move.id,
                            'name': unpaid_journal.name,
                            'date': move.date,
                            'ref':self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': unpaid_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': move_escompte.account_id.id,
                            'company_id': move_escompte.company_id.id,
                            'debit': 0.0,
                            'credit': move_escompte.debit

                            })

                    move_line_pairs_to_reconcile.append([move_line_new.id, move_escompte.id])
                else:
                    raise except_orm(_('Error'), _('Already discounted unpaid.'))
                # Reconcile
                if move_line_pairs_to_reconcile:
                    for pair in move_line_pairs_to_reconcile:
                        self.pool.get('account.move.line').reconcile(self._cr, self._uid, pair)
                # We payed_bill the voucher
                #self.write({'date_unpaid': move.date})
            else:
                raise except_orm(_('Error'), _('Missed journal unpaid or journal discount.'))
        return True


    # @api.multi
    # def action_discount_bill_voucher(self):
    #     '''
    #     Confirm the vouchers given in ids and create the journal entries for each of them
    #     '''
    #     move_line_pool = self.env['account.move.line']
    #     for line in self.move_ids:
    #         if line.account_id == self.partner_id.property_account_receivable_bill:
    #             if not self.partner_id.property_account_receivable_discount_bill:
    #                 # Create the account discount partner.
    #                 code = self.partner_id.property_account_receivable.code
    #                 if '411' in code:
    #                     code = code[3:]
    #                     code = '4140' + code
    #                 if '412' in code:
    #                     code = code[3:]
    #                     code = '4141' + code
    #                 account_pool=self.env['account.account'].search([('code','=','4140000')])
    #                 if account_pool:
		# 	for account in account_pool:
		# 	    parent_id = account.parent_id.id
		# 	    user_type = account.user_type.id
		# 	account_partner_id=self.env['account.account'].create({
		# 			'code': code,
		# 			'name': self.partner_id.name,
		# 			'parent_id': parent_id,
		# 			'type': 'other',
		# 			'user_type': user_type
		# 		    })
		# 	partner_write=self.env['res.partner'].browse(self.partner_id.id)
		# 	partner_write.write({'property_account_receivable_discount_bill': account_partner_id,})
		#         move_line_pool.create({
		# 			'move_id': line.move_id.id,
		# 			'name': line.name,
		# 			'date': line.date,
		# 			'ref': line.ref,
		# 			'partner_id': self.partner_id.id,
		# 			'journal_id': self.journal_id.id,
		# 			'period_id': self.period_id.id,
		# 			'account_id': self.partner_id.property_account_receivable_bill.id,
		# 			'debit': 0.0,
		# 			'credit': line.debit
		# 		    })
		# 	move_line_pool.create({
		# 			'move_id': line.move_id.id,
		# 			'name': line.name,
		# 			'date': line.date,
		# 			'ref': line.ref,
		# 			'partner_id': self.partner_id.id,
		# 			'journal_id': self.journal_bill_id.id,
		# 			'period_id': self.period_id.id,
		# 			'account_id': account_partner_id,
		# 			'debit': line.debit,
		# 			'credit': 0.0
		# 		    })
		#     else:
	 #                raise except_orm(_('Warning'), _('If necessary to create the parent account 414 and the model account 4140000'))
		# if self.partner_id.property_account_receivable_discount_bill:
    #                 # Create the account move line.
    #                 move_line_pool.create({
		# 		    'move_id': line.move_id.id,
		# 		    'name': line.name,
		# 		    'date': line.date,
		# 		    'ref': line.ref,
		# 		    'partner_id': self.partner_id.id,
		# 		    'journal_id': self.journal_id.id,
		# 		    'period_id': self.period_id.id,
		# 		    'account_id': self.partner_id.property_account_receivable_bill.id,
		# 		    'debit': 0.0,
		# 		    'credit': line.debit
		# 		})
		#     move_line_pool.create({
		# 		    'move_id': line.move_id.id,
		# 		    'name': line.name,
		# 		    'date': line.date,
		# 		    'ref': line.ref,
		# 		    'partner_id': self.partner_id.id,
		# 		    'journal_id': self.journal_bill_id.id,
		# 		    'period_id': self.period_id.id,
		# 		    'account_id': self.partner_id.property_account_receivable_discount_bill.id,
		# 		    'debit': line.debit,
		# 		    'credit': 0.0
		# 		})
    #     # We payed_bill the voucher
    #     self.write({'bill_ok': True})
    #     self.write({'discount_bill_ok': True})
    #     self.write({'state_bill': 'discount'})
    #     return True
    #
    # @api.multi
    # def action_paid_discount_bill_voucher(self):
    #     '''
    #     Confirm the vouchers given in ids and create the journal entries for each of them
    #     '''
    #     move_line_pool = self.env['account.move.line']
    #     for line in self.move_ids:
    #         if line.account_id == self.partner_id.property_account_receivable_bill:
    #             # Create the account move line.
    #             move_line_pool.create({
    #                         'move_id': line.move_id.id,
    #                         'name': line.name,
    #                         'date': line.date,
    #                         'ref': line.ref,
    #                         'partner_id': self.partner_id.id,
    #                         'journal_id': self.journal_id.id,
    #                         'period_id': self.period_id.id,
    #                         'account_id': self.partner_id.property_account_receivable_discount_bill.id,
    #                         'debit': 0.0,
    #                         'credit': line.debit
    #                     })
    #             move_line_pool.create({
    #                         'move_id': line.move_id.id,
    #                         'name': line.name,
    #                         'date': line.date,
    #                         'ref': line.ref,
    #                         'partner_id': self.partner_id.id,
    #                         'journal_id': self.journal_bill_id.id,
    #                         'period_id': self.period_id.id,
    #                         'account_id': self.journal_bill_id.default_debit_account_id.id,
    #                         'debit': line.debit,
    #                         'credit': 0.0
    #                     })
    #     # We payed_bill the voucher
    #     self.write({'discount_due_bill_ok': True})
    #     self.write({'state_bill': 'paid_discount'})
    #     return True
    #
    # @api.multi
    # def action_unpaid_discount_bill_voucher(self):
    #     '''
    #     Confirm the vouchers given in ids and create the journal entries for each of them
    #     '''
    #     move_line_pool = self.env['account.move.line']
    #     for line in self.move_ids:
    #         if line.account_id == self.partner_id.property_account_receivable_bill:
    #             # Create the account move line.
    #             move_line_pool.create({
    #                         'move_id': line.move_id.id,
    #                         'name': line.name,
    #                         'date': line.date,
    #                         'ref': line.ref,
    #                         'partner_id': self.partner_id.id,
    #                         'journal_id': self.journal_id.id,
    #                         'period_id': self.period_id.id,
    #                         'account_id': self.partner_id.property_account_receivable_discount_bill.id,
    #                         'debit': 0.0,
    #                         'credit': line.debit
    #                     })
    #             move_line_pool.create({
    #                         'move_id': line.move_id.id,
    #                         'name': line.name,
    #                         'date': line.date,
    #                         'ref': line.ref,
    #                         'partner_id': self.partner_id.id,
    #                         'journal_id': self.journal_id.id,
    #                         'period_id': self.period_id.id,
    #                         'account_id': self.partner_id.property_account_receivable.id,
    #                         'debit': line.debit,
    #                         'credit': 0.0
    #                     })
    #     # We payed_bill the voucher
    #     self.write({'discount_due_bill_ok': True})
    #     self.write({'state_bill': 'unpaid_discount'})
    #     self.write({'state': 'unpaid'})
    #     return True

    # @api.multi
    # def action_return_voucher(self):
    #     """ Changes voucher state to returned.
    #     @return: True
    #     """
    #     self.write({'state': 'returned'})
    #     return True
    #
    # @api.multi
    # def action_replace_voucher(self):
    #     """ Changes voucher state to replace.
    #     @return: True
    #     """
    #     self.write({'state': 'replaced'})
    #     return True


    def recompute_voucher_lines(self, cr, uid, ids, partner_id, journal_id, price, currency_id, ttype, date, context=None):
        """
        Returns a dict that contains new values and context

        @param partner_id: latest value from user input for field partner_id
        @param args: other arguments
        @param context: context arguments, like lang, time zone

        @return: Returns a dict which contains new values, and context
        """
        def _remove_noise_in_o2m():
            """if the line is partially reconciled, then we must pay attention to display it only once and
                in the good o2m.
                This function returns True if the line is considered as noise and should not be displayed
            """
            if line.reconcile_partial_id:
                if currency_id == line.currency_id.id:
                    if line.amount_residual_currency <= 0:
                        return True
                else:
                    if line.amount_residual <= 0:
                        return True
            return False

        if context is None:
            context = {}
        context_multi_currency = context.copy()

        currency_pool = self.pool.get('res.currency')
        move_line_pool = self.pool.get('account.move.line')
        partner_pool = self.pool.get('res.partner')
        journal_pool = self.pool.get('account.journal')
        line_pool = self.pool.get('account.voucher.line')

        #set default values
        default = {
            'value': {'line_dr_ids': [], 'line_cr_ids': [], 'pre_line': False},
        }

        # drop existing lines
        line_ids = ids and line_pool.search(cr, uid, [('voucher_id', '=', ids[0])])
        for line in line_pool.browse(cr, uid, line_ids, context=context):
            if line.type == 'cr':
                default['value']['line_cr_ids'].append((2, line.id))
            else:
                default['value']['line_dr_ids'].append((2, line.id))

        if not partner_id or not journal_id:
            return default

        journal = journal_pool.browse(cr, uid, journal_id, context=context)
        partner = partner_pool.browse(cr, uid, partner_id, context=context)
        currency_id = currency_id or journal.company_id.currency_id.id

        total_credit = 0.0
        total_debit = 0.0
        account_type = None
        if context.get('account_id'):
            account_type = self.pool['account.account'].browse(cr, uid, context['account_id'], context=context).type
        if ttype == 'payment':
            if not account_type:
                account_type = 'payable'
            total_debit = price or 0.0
        else:
            total_credit = price or 0.0
            if not account_type:
                account_type = 'receivable'

        if not context.get('move_line_ids', False):
            ids = move_line_pool.search(cr, uid, [('state','=','valid'), ('account_id.type', '=', account_type), ('reconcile_id', '=', False), ('partner_id', '=', partner_id)], context=context)
        else:
            ids = context['move_line_ids']
        invoice_id = context.get('invoice_id', False)
        company_currency = journal.company_id.currency_id.id
        move_lines_found = []

        #order the lines by most old first
        ids.reverse()
        account_move_lines = move_line_pool.browse(cr, uid, ids, context=context)

        #compute the total debit/credit and look for a matching open amount or invoice
        for line in account_move_lines:
            if _remove_noise_in_o2m():
                continue

            if invoice_id:
                if line.invoice.id == invoice_id:
                    #if the invoice linked to the voucher line is equal to the invoice_id in context
                    #then we assign the amount on that line, whatever the other voucher lines
                    move_lines_found.append(line.id)
            elif currency_id == company_currency:
                #otherwise treatments is the same but with other field names
                if line.amount_residual == price:
                    #if the amount residual is equal the amount voucher, we assign it to that voucher
                    #line, whatever the other voucher lines
                    move_lines_found.append(line.id)
                    break
                #otherwise we will split the voucher amount on each line (by most old first)
                total_credit += line.credit and line.amount_residual or 0.0
                total_debit += line.debit and line.amount_residual or 0.0
            elif currency_id == line.currency_id.id:
                if line.amount_residual_currency == price:
                    move_lines_found.append(line.id)
                    break
                line_residual = currency_pool.compute(cr, uid, company_currency, currency_id, abs(line.amount_residual), context=context_multi_currency)
                total_credit += line.credit and line_residual or 0.0
                total_debit += line.debit and line_residual or 0.0

        remaining_amount = price
        #voucher line creation
        for line in account_move_lines:

            if _remove_noise_in_o2m():
                continue

            if line.currency_id and currency_id == line.currency_id.id:
                amount_original = abs(line.amount_currency)
                amount_unreconciled = abs(line.amount_residual_currency)
            else:
                #always use the amount booked in the company currency as the basis of the conversion into the voucher currency
                amount_original = currency_pool.compute(cr, uid, company_currency, currency_id, line.credit or line.debit or 0.0, context=context_multi_currency)
                amount_unreconciled = currency_pool.compute(cr, uid, company_currency, currency_id, abs(line.amount_residual), context=context_multi_currency)
            line_currency_id = line.currency_id and line.currency_id.id or company_currency
            rs = {
                'name':line.move_id.name,
                'type': line.credit and 'dr' or 'cr',
                'move_line_id':line.id,
                'account_id':line.account_id.id,
                'amount_original': amount_original,
                'amount': (line.id in move_lines_found) and min(abs(remaining_amount), amount_unreconciled) or 0.0,
                'date_original':line.date,
                'date_due':line.date_maturity,
                'amount_unreconciled': amount_unreconciled,
                'currency_id': line_currency_id,
            }
            remaining_amount -= rs['amount']
            #in case a corresponding move_line hasn't been found, we now try to assign the voucher amount
            #on existing invoices: we split voucher amount by most old first, but only for lines in the same currency
            # if not move_lines_found:
            #     if currency_id == line_currency_id:
            #         if line.credit:
            #             amount = min(amount_unreconciled, abs(total_debit))
            #             rs['amount'] = amount
            #             total_debit -= amount
            #         else:
            #             amount = min(amount_unreconciled, abs(total_credit))
            #             rs['amount'] = amount
            #             total_credit -= amount

            if rs['amount_unreconciled'] == rs['amount']:
                rs['reconcile'] = True

            if rs['type'] == 'cr':
                default['value']['line_cr_ids'].append(rs)
            else:
                default['value']['line_dr_ids'].append(rs)

            if len(default['value']['line_cr_ids']) > 0:
                default['value']['pre_line'] = 1
            elif len(default['value']['line_dr_ids']) > 0:
                default['value']['pre_line'] = 1
            default['value']['writeoff_amount'] = self._compute_writeoff_amount(cr, uid, default['value']['line_dr_ids'], default['value']['line_cr_ids'], price, ttype)
        return default


    @api.multi
    def cancel_voucher(self):
        # line_cr_obj=self.env['account.voucher.line'].search([('type','=','cr'),('voucher_id.partner_id','=',self.partner_id.id)])
        # for line_cr in line_cr_obj:
        #     for line in self.line_cr_ids:
        #         if self.id!=line_cr.voucher_id.id and self.number == line_cr.voucher_id.number:
        #             raise except_orm(_('Warning'), _("can't cancel voucher, this payment %s is used in other payment %s ")
        #                              %(self.number, line_cr.voucher_id.number ))

        line_dr_obj = self.env['account.voucher.line'].search([('type', '=', 'dr'), ('voucher_id.partner_id', '=', self.partner_id.id),
                                                               ('voucher_id.state', '!=', 'cancel'), ])
        for line_dr in line_dr_obj:
            if self.id!=line_dr.voucher_id.id  and self.move_id == line_dr.move_line_id.move_id:
                raise except_orm(_('Warning'), _("You have to cancel %s first ")
                                 %(line_dr.voucher_id.number))


        self.write({'bill_ok':False})
        self.write({'discount_bill_ok':False})
        self.write({'discount_due_bill_ok':False})
        return super(account_voucher, self).cancel_voucher()    
        

    # def recompute_voucher_lines(self, cr, uid, ids, partner_id, journal_id, price, currency_id, ttype, date, context=None):
    #     """
    #     Returns a dict that contains new values and context
    #
    #     @param partner_id: latest value from user input for field partner_id
    #     @param args: other arguments
    #     @param context: context arguments, like lang, time zone
    #
    #     @return: Returns a dict which contains new values, and context
    #     """
    #     def _remove_noise_in_o2m():
    #         """if the line is partially reconciled, then we must pay attention to display it only once and
    #             in the good o2m.
    #             This function returns True if the line is considered as noise and should not be displayed
    #         """
    #         if line.reconcile_partial_id:
    #             if currency_id == line.currency_id.id:
    #                 if line.amount_residual_currency <= 0:
    #                     return True
    #             else:
    #                 if line.amount_residual <= 0:
    #                     return True
    #         return False
    #
    #     if context is None:
    #         context = {}
    #     context_multi_currency = context.copy()
    #
    #     currency_pool = self.pool.get('res.currency')
    #     move_line_pool = self.pool.get('account.move.line')
    #     partner_pool = self.pool.get('res.partner')
    #     journal_pool = self.pool.get('account.journal')
    #     line_pool = self.pool.get('account.voucher.line')
    #
    #     #set default values
    #     default = {
    #         'value': {'line_dr_ids': [], 'line_cr_ids': [], 'pre_line': False},
    #     }
    #
    #     # drop existing lines
    #     line_ids = ids and line_pool.search(cr, uid, [('voucher_id', '=', ids[0])])
    #     for line in line_pool.browse(cr, uid, line_ids, context=context):
    #         if line.type == 'cr':
    #             default['value']['line_cr_ids'].append((2, line.id))
    #         else:
    #             default['value']['line_dr_ids'].append((2, line.id))
    #
    #     if not partner_id or not journal_id:
    #         return default
    #
    #     journal = journal_pool.browse(cr, uid, journal_id, context=context)
    #     partner = partner_pool.browse(cr, uid, partner_id, context=context)
    #     currency_id = currency_id or journal.company_id.currency_id.id
    #
    #     total_credit = 0.0
    #     total_debit = 0.0
    #     account_type = None
    #     if context.get('account_id'):
    #         account_type = self.pool['account.account'].browse(cr, uid, context['account_id'], context=context).type
    #     if ttype == 'payment':
    #         if not account_type:
    #             account_type = 'payable'
    #         total_debit = price or 0.0
    #     else:
    #         total_credit = price or 0.0
    #         if not account_type:
    #             account_type = 'receivable'
    #
    #     if not context.get('move_line_ids', False):
    #         ids = move_line_pool.search(cr, uid, [('state','=','valid'), ('account_id.type', '=', account_type), ('reconcile_id', '=', False), ('partner_id', '=', partner_id)], context=context)
    #     else:
    #         ids = context['move_line_ids']
    #     invoice_id = context.get('invoice_id', False)
    #     company_currency = journal.company_id.currency_id.id
    #     move_lines_found = []
    #
    #     #order the lines by most old first
    #     ids.reverse()
    #     account_move_lines = move_line_pool.browse(cr, uid, ids, context=context)
    #
    #     #compute the total debit/credit and look for a matching open amount or invoice
    #     for line in account_move_lines:
    #         if _remove_noise_in_o2m():
    #             continue
    #
    #         if invoice_id:
    #             if line.invoice.id == invoice_id:
    #                 #if the invoice linked to the voucher line is equal to the invoice_id in context
    #                 #then we assign the amount on that line, whatever the other voucher lines
    #                 move_lines_found.append(line.id)
    #         elif currency_id == company_currency:
    #             #otherwise treatments is the same but with other field names
    #             if line.amount_residual == price:
    #                 #if the amount residual is equal the amount voucher, we assign it to that voucher
    #                 #line, whatever the other voucher lines
    #                 move_lines_found.append(line.id)
    #                 break
    #             #otherwise we will split the voucher amount on each line (by most old first)
    #             total_credit += line.credit or 0.0
    #             total_debit += line.debit or 0.0
    #         elif currency_id == line.currency_id.id:
    #             if line.amount_residual_currency == price:
    #                 move_lines_found.append(line.id)
    #                 break
    #             total_credit += line.credit and line.amount_currency or 0.0
    #             total_debit += line.debit and line.amount_currency or 0.0
    #
    #     remaining_amount = price
    #     #voucher line creation
    #     for line in account_move_lines:
    #
    #         if _remove_noise_in_o2m():
    #             continue
    #
    #
    #         amount_inv_original = abs(line.amount_currency)
    #         amount_inv_unreconciled = abs(line.amount_residual_currency)
    #         amount=0.0
    #         voucher_ids=self.search(cr,uid,[('partner_id','=',line.partner_id.id),('state', '=', 'confirmed'),('code', 'in', ['CH','CHAV','CHAVE'])])
    #         if (len(voucher_ids)>0):
    #             voucher_line_ids=line_pool.search(cr,uid,[('voucher_id','in',voucher_ids),('move_line_id','=',line.id)])
    #             voucher_line_id = line_pool.browse(cr,uid,voucher_line_ids)
    #             for line_voucher in voucher_line_id :
    #                 if line_voucher.voucher_id.currency_id.id!= currency_id:
    #                     amount_converti=(currency_pool.compute(cr, uid, line_voucher.voucher_id.currency_id.id, currency_id, abs(line_voucher.amount), context=context_multi_currency))
    #                     amount = amount + amount_converti
    #                 else:
    #                     amount = amount + line_voucher.amount
    #         if line.currency_id and currency_id == line.currency_id.id:
    #             amount_original = abs(line.amount_currency)
    #             amount_unreconciled = abs(line.amount_residual_currency)
    #             amount_unreconciled_confirmed = amount_unreconciled - amount
    #         else:
    #             #always use the amount booked in the company currency as the basis of the conversion into the voucher currency
    #             amount_original = currency_pool.compute(cr, uid, company_currency, currency_id, line.credit or line.debit or 0.0, context=context_multi_currency)
    #             amount_unreconciled = currency_pool.compute(cr, uid, company_currency, currency_id, abs(line.amount_residual), context=context_multi_currency)
    #             amount_unreconciled_confirmed = amount_unreconciled - amount
    #         line_currency_id = line.currency_id and line.currency_id.id or company_currency
    #         if(amount_unreconciled_confirmed>0):
    #             rs = {
    #                 'name':line.move_id.name,
    #                 'type': line.credit and 'dr' or 'cr',
    #                 'move_line_id':line.id,
    #                 'account_id':line.account_id.id,
    #                 'amount_original': amount_original,
    #                 'amount_inv_original': amount_inv_original,
    #                 'amount': (line.id in move_lines_found) and min(abs(remaining_amount), amount_unreconciled) or 0.0,
    #                 'date_original':line.date,
    #                 'date_due':line.date_maturity,
    #                 'amount_unreconciled': amount_unreconciled,
    #                 'amount_unreconciled_confirmed': amount_unreconciled_confirmed,
    #                 'currency_id': line_currency_id,
    #             }
    #             remaining_amount -= rs['amount']
    #             #in case a corresponding move_line hasn't been found, we now try to assign the voucher amount
    #             #on existing invoices: we split voucher amount by most old first, but only for lines in the same currency
    #             #if not move_lines_found:
    #                # if currency_id == line_currency_id:
    #                     #if line.credit:
    #                        # amount = min(amount_unreconciled, abs(total_debit))
    #                         #rs['amount'] = amount
    #                         #total_debit -= amount
    #                     #else:
    #                         #amount = min(amount_unreconciled, abs(total_credit))
    #                         #rs['amount'] = amount
    #                         #total_credit -= amount
    #
    #             if rs['amount_unreconciled'] == rs['amount']:
    #                 rs['reconcile'] = True
    #
    #             if rs['type'] == 'cr':
    #                 default['value']['line_cr_ids'].append(rs)
    #             else:
    #                 default['value']['line_dr_ids'].append(rs)
    #
    #             if len(default['value']['line_cr_ids']) > 0:
    #                 default['value']['pre_line'] = 1
    #             elif len(default['value']['line_dr_ids']) > 0:
    #                 default['value']['pre_line'] = 1
    #             default['value']['writeoff_amount'] = self._compute_writeoff_amount(cr, uid, default['value']['line_dr_ids'], default['value']['line_cr_ids'], price, ttype)
    #     return default


class payment_slip(models.Model):
   
    _name = 'payment.slip'
    _inherit = ['mail.thread']
    _order = 'id DESC'

    @api.multi
    def onchange_slip_no(self, slip_no):
        return {'value': {'slip_no_copy': slip_no}}

    @api.one
    @api.depends('voucher_ids')
    def _compute_total(self):
        total = 0.0
        if self.voucher_ids:
            for voucher in self.voucher_ids:
                total = total + voucher.amount
        self.total = total

    slip_no = fields.Char('Payment Slip Number', default=lambda self: self.env['ir.sequence'].get('payment.slip.seq'))
    slip_no_copy = fields.Char(string='Payment Slip Number', related='slip_no', store=False)
    res_partner_bank_id = fields.Many2one('res.partner.bank', string='Bank', readonly=True,
                                          states={'draft': [('readonly', False)]})
    date_slip = fields.Date(string='Date', readonly=True, select=True, default=lambda *a: time.strftime('%Y-%m-%d'))
    type_payment_slip = fields.Selection(
        [('cashing_check', 'Cashing Check'), ('cashing_bill', 'Cashing Bill of Exchange'),
         ('discounting_bill', 'Discounting Bill of Exchange')], string='Type', readonly=True,
        states={'draft': [('readonly', False)]})
    state = fields.Selection([('draft', 'Draft'), ('versed', 'Versed'), ], string='Status', readonly=True, select=True,
                             default='draft')
    voucher_ids = fields.Many2many('account.voucher', 'payment_slip_rel', 'voucher_id', 'payment_slip_id',
                                   string='Account Voucher', readonly=True, states={'draft': [('readonly', False)]})
    total = fields.Float(compute='_compute_total', string='Total')

    _sql_constraints = [('uniq_name', 'unique(slip_no)', 'This Reg.No is number already registered!')]
    
    @api.multi
    @api.depends('type_payment_slip')
    def onchange_type_payment_slip(self, type_payment_slip):
        voucher_ids = []
        if type_payment_slip == 'cashing_check': 
            voucher_ids = self.env['account.voucher'].search_read([('code', 'in', ['CH', 'CHAV','CHAVE']),('state','=','confirmed'),('payment_slip_ids','=',False)])
        if type_payment_slip == 'cashing_bill':
            voucher_ids = self.env['account.voucher'].search_read([('code', 'in', ['T180', 'T150', 'T120', 'T30', 'T45', 'T60', 'T90', 'TAV', 'AVAL', 'TREUR']),('state','=','confirmed'),('payment_slip_ids','=',False)])
        if type_payment_slip == 'discounting_bill': 
            voucher_ids = self.env['account.voucher'].search_read([('code', 'in', ['T180', 'T150', 'T120', 'T30', 'T45', 'T60', 'T90', 'TAV', 'AVAL', 'TREUR']),('state','=','confirmed'),('payment_slip_ids','=',False)])
        return {'value' : {'voucher_ids' : voucher_ids}} 

    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            slip_no = d.get('slip_no','')
            if slip_no:
                name = '%s' % (slip_no)
            return (d['id'], name)

        result = []
        for slip in self.browse(cr, user, ids, context=context):
            mydict = {
		'id': slip.id,
		'slip_no': slip.slip_no,
		}
	    result.append(_name_get(mydict))
        return result
        
    @api.multi 
    def action_versed(self):
        """ Changes voucher state to replace.
        @return: True
        """
        self.write({'state': 'versed'})
        return True

    @api.multi
    def action_open(self):
        """ Changes book state to assigned.
        @return: True
        """
        self.write({'state': 'draft'})
        return True

class account_voucher_line(models.Model):
    _inherit = 'account.voucher.line'

    @api.one       
    def _compute_inv_balance(self):
        move_line = self.move_line_id or False
        if not move_line:
            self.amount_inv_original = 0.0
            self.amount_inv_unreconciled = 0.0
        else: 
            self.amount_inv_original = abs(move_line.amount_currency)
            self.amount_inv_unreconciled = abs(move_line.amount_residual_currency)

    @api.one
    def _get_inv_rate(self):
        move_line = self.move_line_id or False
        inv=False

        if move_line:
            move=move_line.move_id
            inv=self.env['account.invoice'].search([('move_id','=',move.id)])
        if not inv:
            self.invoice_rate = 0.0
        else:
            if inv.type in ('out_invoice', 'out_refund'):
                self.invoice_rate= inv.sale_rate
            elif inv.type in ('in_invoice','in_refund'):
                self.invoice_rate= inv.rate

    @api.one
    def _get_amount_invoice_rate(self):
        if self.invoice_rate > 0:
            self.amount_invoice_rate = self.amount / self.invoice_rate

    amount_inv_original = fields.Float(string='Original Invoice Amount', compute='_compute_inv_balance', multi='_compute_inv_balance', store=True, digits=dp.get_precision('Account'))
    amount_inv_unreconciled = fields.Float(string='Open Invoice Balance', compute='_compute_inv_balance', multi='_compute_inv_balance', store=True, digits=dp.get_precision('Account'))
    invoice_rate= fields.Float(string='Invoice rate', compute='_get_inv_rate', store=False, digits=dp.get_precision('Account'))
    amount_invoice_rate = fields.Float(string='Amount in invoice rate', compute='_get_amount_invoice_rate', store=False,
                                digits=dp.get_precision('Account'))


class account_move_line(models.Model):
    _inherit = 'account.move.line'
  
    def name_get(self, cr, uid, ids, context=None):
        if not ids:
            return []
        result = []
        for line in self.browse(cr, uid, ids, context=context):
            if line.invoice.supplier_invoice_number:
                result.append((line.id, (line.move_id.name or '')+' ('+line.invoice.supplier_invoice_number+')'))
            else:
                result.append((line.id, line.move_id.name))
        return result

class account_journal(models.Model):
    _inherit = 'account.journal'

    display_paiement = fields.Boolean('Display in paiement')
    unpaid_journal_id = fields.Many2one('account.journal', string="Unpaid Journal")
    discount_journal_id= fields.Many2one('account.journal', string="Discount journal")