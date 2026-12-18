# -*- coding: utf-8 -*-

import base64
import io
import re
import zipfile

from datetime import date, timedelta
from openerp import models, fields, api, _
from openerp.exceptions import Warning
import logging
_logger = logging.getLogger(__name__)



class SupplierInvoiceAttachmentWizard(models.TransientModel):
    _name = 'supplier.invoice.attachment.wizard'
    _description = 'Export supplier invoices attachments'

    date_from = fields.Date(string='Start Date',required=True, default=((date.today().replace(day=1))-timedelta(days=1)).replace(day=1))
    date_to = fields.Date(string='End Date',required=True, default=(date.today().replace(day=1))-timedelta(days=1) )

    @api.multi
    def action_download(self):
        self.ensure_one()

        if self.date_from > self.date_to:
            raise Warning(
                _('The start date must be earlier than or equal to the end date.')
            )

        # Recherche des factures fournisseurs
        invoices = self.env['account.invoice'].search([
            ('type', '=', 'in_invoice'),
            ('state', 'not in', ['draft','cancel']),
            ('date_invoice', '>=', self.date_from),
            ('date_invoice', '<=', self.date_to),
        ])
        #_logger.info('INVOICES  %s:', invoices) 
        if not invoices:
            raise Warning(_('No supplier invoice found between the two dates.'))

        zip_buffer = io.BytesIO()
        attachment_count = 0

        with zipfile.ZipFile(zip_buffer,mode='w', compression=zipfile.ZIP_DEFLATED) as zip_file:
            for invoice in invoices:
                partner_name = (invoice.partner_id.name or 'Fournisseur')
                #invoice_number = ( invoice.number or invoice.name or 'facture_%s' % invoice.id)
                partner_name = self._sanitize_filename(partner_name)
                #invoice_number = self._sanitize_filename( invoice_number)
                directory = '%s' % (
                    #invoice_number,
                    partner_name
                )
                attachments = self.env['ir.attachment'].search([
                    ('res_model', '=', 'account.invoice'),
                    ('res_id', '=', invoice.id),
                ])

                for attachment in attachments:

                    if not attachment.name:
                        continue

                    if not attachment.datas:
                        continue

                    try:
                        file_data = base64.b64decode(
                            attachment.datas
                        )
                    except Exception:
                        continue

                    filename = self._sanitize_filename(
                        attachment.name
                    )

                    zip_path = '%s/%s' % (directory,filename)

                    # Gestion des doublons
                    existing_names = zip_file.namelist()

                    if zip_path in existing_names:
                        base_name, extension = (self._split_filename(filename))
                        counter = 2
                        while True:
                            new_filename = '%s_%s%s' % (base_name,counter, extension)
                            new_zip_path = '%s/%s' % (directory,new_filename)
                            if new_zip_path not in existing_names:
                                zip_path = new_zip_path
                                break

                            counter += 1

                    zip_file.writestr(zip_path,file_data)

                    attachment_count += 1

        if attachment_count == 0:
            raise Warning(_('The invoices found do not contain any attachments.'))

        zip_buffer.seek(0)

        zip_data = base64.b64encode(zip_buffer.read())

        filename = ('factures_fournisseurs_%s_%s.zip' % (self.date_from,self.date_to))

        download_attachment = self.env['ir.attachment'].create({
            'name': filename,
            'datas': zip_data,
            'datas_fname': filename,
            'type': 'binary',
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/zip',
        })
        #_logger.info('download_attachment  %s:', download_attachment) 
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/binary/saveas?model=ir.attachment&field=datas&id=%s&filename_field=datas_fname' % download_attachment.id,
            'target': 'self',
        }

    @staticmethod
    def _sanitize_filename(filename):

        if not filename:
            return 'fichier'

        filename = re.sub(r'[\\/:*?"<>|]','_',filename)

        filename = re.sub( r'\s+',' ',filename)

        filename = filename.strip()

        if not filename:
            filename = 'fichier'

        return filename

    @staticmethod
    def _split_filename(filename):

        if '.' in filename:

            position = filename.rfind('.')

            return (
                filename[:position],
                filename[position:]
            )

        return filename, ''
    
    
class DeclarationAttachmentWizard(models.TransientModel):
    _name = 'declaration.attachment.wizard'
    _description = 'Export declaration attachments'

    date_from = fields.Date(string='Start Date',required=True, default=((date.today().replace(day=1))-timedelta(days=1)).replace(day=1))
    date_to = fields.Date(string='End Date',required=True, default=(date.today().replace(day=1))-timedelta(days=1) )

    @api.multi
    def action_download(self):
        self.ensure_one()

        if self.date_from > self.date_to:
            raise Warning(
                _('The start date must be earlier than or equal to the end date.')
            )

        # Recherche des factures fournisseurs
        declarations = self.env['declaration'].search([
            ('date', '>=', self.date_from),
            ('date', '<=', self.date_to),
        ])
        #_logger.info('INVOICES  %s:', declarations) 
        if not declarations:
            raise Warning(_('No declarations found between the two dates.'))

        zip_buffer = io.BytesIO()
        attachment_count = 0

        with zipfile.ZipFile(zip_buffer,mode='w', compression=zipfile.ZIP_DEFLATED) as zip_file:
            for declaration in declarations:
                partner_name = (declaration.partner_id.name or 'Fournisseur')
                #invoice_number = ( declarations.number or declarations.name or 'declaration_%s' % declarations.id)
                partner_name = self._sanitize_filename(partner_name)
                #invoice_number = self._sanitize_filename( invoice_number)
                directory = '%s' % (
                    #invoice_number,
                    partner_name
                )
                
                attachments = self.env['ir.attachment'].search([
                    ('res_model', '=', 'declaration'),
                    ('res_id', '=', declaration.id),
                    '|','|','|',
                    ('name', 'ilike', 'dec'),
                    ('name', 'ilike', 'ss'),
                    ('name', 'ilike', 'se'),
                    ('name', 'ilike', 'sn'),
                ])

                for attachment in attachments:

                    if not attachment.name:
                        continue

                    if not attachment.datas:
                        continue

                    try:
                        file_data = base64.b64decode(
                            attachment.datas
                        )
                    except Exception:
                        continue

                    filename = self._sanitize_filename(
                        attachment.name
                    )

                    zip_path = '%s/%s' % (directory,filename)

                    # Gestion des doublons
                    existing_names = zip_file.namelist()

                    if zip_path in existing_names:
                        base_name, extension = (self._split_filename(filename))
                        counter = 2
                        while True:
                            new_filename = '%s_%s%s' % (base_name,counter, extension)
                            new_zip_path = '%s/%s' % (directory,new_filename)
                            if new_zip_path not in existing_names:
                                zip_path = new_zip_path
                                break

                            counter += 1

                    zip_file.writestr(zip_path,file_data)

                    attachment_count += 1

        if attachment_count == 0:
            raise Warning(_('The declarations found do not contain any attachments.'))

        zip_buffer.seek(0)

        zip_data = base64.b64encode(zip_buffer.read())

        filename = ('declarations_fournisseurs_%s_%s.zip' % (self.date_from,self.date_to))

        download_attachment = self.env['ir.attachment'].create({
            'name': filename,
            'datas': zip_data,
            'datas_fname': filename,
            'type': 'binary',
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/zip',
        })
        #_logger.info('download_attachment  %s:', download_attachment) 
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/binary/saveas?model=ir.attachment&field=datas&id=%s&filename_field=datas_fname' % download_attachment.id,
            'target': 'self',
        }

    @staticmethod
    def _sanitize_filename(filename):

        if not filename:
            return 'fichier'

        filename = re.sub(r'[\\/:*?"<>|]','_',filename)

        filename = re.sub( r'\s+',' ',filename)

        filename = filename.strip()

        if not filename:
            filename = 'fichier'

        return filename

    @staticmethod
    def _split_filename(filename):

        if '.' in filename:

            position = filename.rfind('.')

            return (
                filename[:position],
                filename[position:]
            )

        return filename, ''