"use strict";

/**
 * ALLSKYAPIUSERS
 * The "API Users" page: lists the users of the Allsky API server and adds, resets
 * and deletes read-only ones.  A generated password is only ever shown in a dialog.
 */
class ALLSKYAPIUSERS {
    #url = 'includes/apiusersutils.php';

    constructor() {
        $('#as-apiusers-add').on('submit', (e) => {
            e.preventDefault();
            this.#post('AddUser', $('#as-apiusers-name').val()).then((r) => {
                $('#as-apiusers-name').val('');
                this.#showPassword(r.username, r.password, 'User added');
                this.#load();
            });
        });

        $('#as-apiusers-table').on('click', '[data-action]', (e) => {
            const user = $(e.currentTarget).data('user');
            if ($(e.currentTarget).data('action') === 'reset') {
                this.#confirm(`Generate a new password for <b>${$('<div>').text(user).html()}</b>? The old password stops working.`, () => {
                    this.#post('ResetPassword', user).then((r) => this.#showPassword(r.username, r.password, 'New password'));
                });
            } else {
                this.#confirm(`Delete <b>${$('<div>').text(user).html()}</b>? Programs using it can no longer connect.`, () => {
                    this.#post('DeleteUser', user).then(() => this.#load());
                });
            }
        });

        this.#load();
    }

    #csrf() {
        return $('#csrf_token').val() || '';
    }

    #error(xhr) {
        const msg = (xhr.responseJSON && xhr.responseJSON.message) || xhr.statusText || 'Request failed.';
        bootbox.alert({ title: 'An error has occurred', message: $('<div>').text(msg).html() });
    }

    #post(request, username) {
        return new Promise((resolve) => {
            $.ajax({
                url: `${this.#url}?request=${request}`,
                type: 'POST',
                data: { username: username },
                headers: { 'X-CSRF-Token': this.#csrf() },
                dataType: 'json',
                success: resolve,
                error: (xhr) => this.#error(xhr)
            });
        });
    }

    #confirm(message, onYes) {
        bootbox.confirm({
            title: 'Please confirm',
            message: message,
            callback: (ok) => { if (ok) onYes(); }
        });
    }

    #showPassword(user, password, title) {
        const dialog = bootbox.dialog({
            title: title,
            message: '<p>User: <code class="as-apiusers-user"></code></p>' +
                '<p>Password: <code class="as-apiusers-password"></code></p>' +
                '<p class="text-danger">This password is shown only once. Copy it now.</p>',
            buttons: {
                copy: {
                    label: 'Copy password',
                    className: 'btn-default',
                    callback: () => {
                        if (navigator.clipboard) navigator.clipboard.writeText(password);
                        return false;
                    }
                },
                ok: { label: 'Done', className: 'btn-info' }
            }
        });
        dialog.find('.as-apiusers-user').text(user);
        dialog.find('.as-apiusers-password').text(password);
    }

    #load() {
        $.ajax({
            url: `${this.#url}?request=Users`,
            type: 'GET',
            dataType: 'json',
            success: (response) => {
                const body = $('#as-apiusers-table tbody').empty();
                (response.users || []).forEach((u) => {
                    const row = $('<tr>');
                    row.append($('<td>').text(u.username));
                    row.append($('<td>').text(u.managed ? 'Read-only' : (u.access === 'full' ? 'Full access' : 'Custom access')));
                    const actions = $('<td class="text-right">');
                    if (u.managed) {
                        actions.append($('<button type="button" class="btn btn-default btn-sm" data-action="reset">').data('user', u.username).text('New password'));
                        actions.append(' ');
                        actions.append($('<button type="button" class="btn btn-danger btn-sm" data-action="delete">').data('user', u.username).text('Delete'));
                    } else {
                        actions.append($('<span class="text-muted">').text('Not changeable here'));
                    }
                    row.append(actions);
                    body.append(row);
                });
            },
            error: (xhr) => this.#error(xhr)
        });
    }
}
