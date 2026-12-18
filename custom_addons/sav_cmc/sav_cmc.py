# -*- coding: utf-8 -*-

from openerp import models, fields, api
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning


class intervention_book(models.Model):

    _name = 'intervention.book'
    _inherit = ['mail.thread']




    sequence = fields.Char(string='Sequence', readonly=True, states={'draft':[('readonly',False)]})
    number_start = fields.Integer(string='Start Number')
    number_end = fields.Integer(string='End Number')
    partner_id = fields.Many2one('res.partner', string='Technician', readonly=True, states={'draft': [('readonly', False)]})
    state = fields.Selection([('draft', 'Draft'), ('assigned', 'Assigned'), ('cleared', 'Cleared'), ('cancel', 'Cancel'),], string='Status', readonly=True, select=True, default='draft')


    _sql_constraints = [('uniq_number_start', 'unique(number_start)', 'This number_start is number already registered!'),('uniq_number_end', 'unique(number_end)', 'This number_end is number already registered!')]

    @api.multi
    @api.depends('sequence')
    def name_get(self):
        result = []
        for intervention_book in self:
            name =  intervention_book.sequence
            result.append((intervention_book.id, name))
        return result


    @api.model
    def create(self, vals):
        vals['sequence'] = self.env['ir.sequence'].get('intervention.book')
        return super(intervention_book, self).create(vals)

    @api.multi
    def action_assigned(self):
        """ Changes book state to assigned.
        @return: True
        """
        book=self.search([('partner_id','=',self.partner_id.name),('state', '=', 'assigned')])
        if not self.partner_id.name:
            raise except_orm(_('Warning'), _('Choosing before Name of Technician'))
        if book:
            raise except_orm(_('This name of Technician already exist in book where state is assigned:'), _(book[0].sequence))

        self.write({'state': 'assigned'})
        return True

    @api.multi
    def action_cleared(self):
        """ Changes book state to cleared.
        @return: True
        """
        message = ''
        for i in range(int(self.number_start),int(self.number_end)+1):
            intervention = self.env['technical.intervention'].search([('book_number','=',i)])
            if not intervention:
                message=message+str(i)+","+" "
        if message != '':
            raise except_orm(_('The following numbers are missing:'), _(message))

        self.write({'state': 'cleared'})
        return True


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


class technical_intervention(models.Model):
    _name = "technical.intervention"
    _inherit = ['mail.thread']


    @api.one
    @api.depends('book_number')
    def _get_intervention_book(self):
        book=self.env['intervention.book'].search([('number_start','<=',self.book_number), ('number_end', '>=', self.book_number)])
        self.intervention_book= book.id

    @api.one
    @api.depends('product_ids', 'external_machine_ids')
    def _nbr_machine(self):
        self.nbr_machine += len(self.product_ids) + len(self.external_machine_ids)


    name = fields.Char(string='Action name')
    date = fields.Date(string='Date', help='Date Technical Intervention.')
    partner_id = fields.Many2one('res.partner', string='Partner')
    contact = fields.Char(string='Contact')
    book_number = fields.Integer(string='Number of Book', size=6, readonly=True, default=False, states={'draft': [('readonly', False)]})
    intervention_book = fields.Many2one('intervention.book', compute='_get_intervention_book', string='Intervention Book', store=False)
    technicien = fields.Char(string='Technician', size=20)
    hour = fields.Char(string='Hour')
    time = fields.Char(string='Time')
    observation = fields.Text(string='Observation')
    product_ids =  fields.Many2many('machine.serial.number','intervention_machine_rel','technical_intervention_id','machine_serial_number_id', string="Product Details")
    type_intervention = fields.Many2many('type.intervention', 'intervention_type_rel','technical_intervention_id','intervention_type_id', string='Type of intervention')
    nature_intervention = fields.Many2many('nature.intervention', 'intervention_nature_rel','technical_intervention_id','intervention_nature_id', string='Nature of intervention')
    raison_intervention = fields.Many2many('raison.intervention', 'intervention_raison_rel','technical_intervention_id','intervention_raison_id', string='Raison of intervention')
    exchange = fields.Selection(selection=[('yes', 'YES'),('no', 'NO')],string='Composition Exchange')
    other_nature = fields.Char(string='Other')
    localistation_nature = fields.Char(string='Localisation')
    exchange_note = fields.Text(string='Exchange note')
    customer_observation = fields.Text(string='Customer observation')
    date_details_ids = fields.One2many('date.details','technical_intervention_id', string='Date details')
    external_machine_ids = fields.One2many('external.machine.serial.number','technical_intervention_id', string='External machine')
    state = fields.Selection(selection=[('draft', 'Draft'),('confirmed', 'Confirmed'),('cancel', 'Cancel')], default='draft', track_visibility='onchange')
    nbr_machine = fields.Float(compute='_nbr_machine', string="number of machine")

    @api.multi
    def onchange_book_number(self, book_number=False):
        technicien=False
        book = self.env['intervention.book'].search(
            [('number_start', '<=', book_number), ('number_end', '>=', book_number)])
        if book:
            technicien = book.partner_id.name
        return {'value' : {'technicien' : technicien}}

    @api.multi
    def startup_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'sav_cmc.report_technical_intervention')

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].get('technical.intervention')
        if vals['book_number']==0:
            vals['book_number']=False
        return super(technical_intervention, self).create(vals)
        
    @api.multi         
    def action_confirmed(self):
        """ Changes state to confirmed.
        @return: True
        """

        warning=""
        book_cleared=self.env['intervention.book'].search([('number_start','<=',self.book_number), ('number_end', '>=', self.book_number), ('state', '=', 'cleared')])
        book=self.env['intervention.book'].search([('number_start','<=',self.book_number), ('number_end', '>=', self.book_number), ('state', '=', 'assigned')])
        intervention=self.env['technical.intervention'].search([('book_number','=',self.book_number),('id','!=',self.id)])
        if self.book_number:
            if not book:
                raise except_orm(_('This number is not found in intervention book'), _(warning))
            if book_cleared:
                raise except_orm(_('This number already exist in intervention book where state is cleared'), _(book_cleared.sequence))
            if intervention:
                raise except_orm(_('This number already exist in other intervention'), _(intervention[0].book_number))

        else:
            if self.book_number==0 and self.type_intervention.id==6:
                self.write({'book_number':False,})
            else:
                raise except_orm(_('This number is not found in intervention book'), _(warning))
        self.write({'state': 'confirmed'})
        return True

class date_details(models.Model):
    _name = "date.details"

    technical_intervention_id = fields.Many2one('technical.intervention', string='Technical intervention')
    date = fields.Date('Date')
    hr_start = fields.Integer('Hr Start')
    hr_end = fields.Integer('Hr End')

class type_intervention(models.Model):
    _name = "type.intervention"

    name = fields.Char('Name')


class nature_intervention(models.Model):
    _name = "nature.intervention"

    name = fields.Char('Name')

class raison_intervention(models.Model):
    _name = "raison.intervention"

    name = fields.Char('Name')

class external_machine_serial_number(models.Model):
    _name = "external.machine.serial.number"

    serial_number = fields.Char(String="Serial number")
    machine = fields.Char(string="Machine")
    technical_intervention_id = fields.Many2one('technical.intervention', string='Technical intervention')



