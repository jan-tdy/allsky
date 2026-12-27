<?php

if (basename(__FILE__) === basename($_SERVER['SCRIPT_FILENAME'])) {
	include_once('functions.php');
	redirect("/index.php");
}

function DisplayApiUsers()
{
	global $useLogin, $settings_array;
	global $pageHeaderTitle, $pageIcon, $pageHelp;

	$remoteAccess = getVariableOrDefault($settings_array, 'apiserverremoteaccess', false) === "true";
	$host = htmlspecialchars(gethostname() ?: 'allsky', ENT_QUOTES);
?>
<div class="container">
	<div class="col-md-8 col-md-offset-2 panel-style">
		<div class="panel panel-allsky">
			<div class="panel-heading clearfix">
				<span><i class="<?php echo $pageIcon ?>"></i> <?php echo $pageHeaderTitle ?></span>
				<?php if (!empty($pageHelp)) { doHelpLink($pageHelp); } ?>
			</div>
			<div class="panel-body">
				<p>
					Read-only users let other programs, for example Home Assistant, read Allsky's
					status, variables and images through the Allsky API server without being able to
					control Allsky.
				</p>
<?php if (!$useLogin) { ?>
				<div class="alert alert-warning" role="alert">
					API users can only be managed while the WebUI login is on.
					Turn it on on the <a href="index.php?page=auth_conf">Change Password</a> page.
				</div>
<?php } else { ?>
<?php if (!$remoteAccess) { ?>
				<div class="alert alert-info" role="alert">
					<strong>Remote Access</strong> is off, so only programs on this Pi can use the API.
					Turn it on in <a href="index.php?page=configuration">Allsky Settings</a>, section
					<em>Allsky API Server</em>, so other computers can connect.
				</div>
<?php } ?>
				<p>
					Clients connect to <code>http://<?php echo $host ?>.local:8090</code> (or the Pi's IP address)
					and log in at <code>/login</code> with the user name and password below.
					The API server does not use HTTPS, so only use it on a network you trust.
				</p>
				<form role="form" id="as-apiusers-add" action="includes/apiusersutils.php?request=AddUser" method="POST">
					<?php CSRFToken() ?>
					<div class="input-group">
						<input type="text" name="username" id="as-apiusers-name" class="form-control"
							placeholder="User name, e.g. homeassistant" maxlength="32"
							pattern="[A-Za-z0-9][A-Za-z0-9._\-]{0,31}" required="required" autocomplete="off">
						<span class="input-group-btn">
							<button type="submit" class="btn btn-primary"><i class="fa-solid fa-plus"></i> Add read-only user</button>
						</span>
					</div>
					<p class="help-block">1-32 letters, digits, <code>.</code> <code>_</code> or <code>-</code>, starting with a letter or digit. The password is generated and shown once.</p>
				</form>
				<table class="table table-striped" id="as-apiusers-table">
					<thead><tr><th>User</th><th>Access</th><th class="text-right">Actions</th></tr></thead>
					<tbody><tr><td colspan="3">Loading...</td></tr></tbody>
				</table>
				<p class="help-block">
					Users with more access than read-only, such as the built-in user, are shown but cannot be changed here.
				</p>
<?php } ?>
			</div>
		</div>
	</div>

<?php if ($useLogin) { ?>
	<script>
		$(document).ready(function() {
			new ALLSKYAPIUSERS();
		});
	</script>
	<?php
		echo addAsset([
			'/js/allsky-apiusers/allsky-apiusers.js',
			'/js/jquery-loading-overlay/dist/loadingoverlay.min.js',
			'/js/bootbox/bootbox.all.js',
			'/js/bootbox/bootbox.locales.min.js'
		]);
	?>
<?php } ?>
</div>
<?php
}
