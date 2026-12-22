Apache
======

1. Install Packages
-------------------

PostgreSQL is installed from its upstream repos to get a more recent version.

.. tab:: AlmaLinux / RockyLinux

    First, enable EPEL:

    .. code-block:: shell

        dnf install -y epel-release
        dnf config-manager --set-enabled crb

    Run these commands to use the upstream Postgres package repository:

    .. code-block:: shell

        dnf install -y https://download.postgresql.org/pub/repos/yum/reporpms/EL-9-x86_64/pgdg-redhat-repo-latest.noarch.rpm
        dnf -qy module disable postgresql

    Now install all the required packages:

    .. code-block:: shell

        dnf install -y postgresql16 postgresql16-server postgresql16-libs postgresql16-devel postgresql16-contrib
        dnf install -y git gcc make redis httpd mod_ssl mod_xsendfile
        dnf install -y libjpeg-turbo-devel libxslt-devel libxml2-devel libffi-devel pcre-devel libyaml-devel zlib-devel bzip2 bzip2-devel readline-devel sqlite sqlite-devel openssl-devel xz xz-devel findutils libuuid-devel tar pango
        /usr/pgsql-16/bin/postgresql-16-setup initdb
        systemctl start postgresql-16.service redis.service

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        apt install -y lsb-release wget curl gnupg
        wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | gpg --dearmor > /usr/share/keyrings/pgdg-archive-keyring.gpg
        echo "deb [signed-by=/usr/share/keyrings/pgdg-archive-keyring.gpg] https://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list
        apt update
        apt install -y --install-recommends postgresql-16 libpq-dev apache2 libapache2-mod-proxy-uwsgi libapache2-mod-xsendfile libxslt1-dev libxml2-dev libffi-dev libpcre2-dev libyaml-dev libssl-dev zlib1g-dev libbz2-dev libreadline-dev libsqlite3-dev libncurses5-dev libncursesw5-dev xz-utils liblzma-dev uuid-dev build-essential redis-server git libpango1.0-dev

    The name of the libjpeg package depends on your distribution:

    .. tab:: Debian

        .. code-block:: shell

            apt install -y libjpeg62-turbo-dev

    .. tab:: Ubuntu

        .. code-block:: shell

            apt install -y libjpeg-turbo8-dev

    Afterwards, make sure the services you just installed are running:

    .. code-block:: shell

        systemctl start postgresql.service redis-server.service


2. Create a Database
--------------------

Let's create a user and database for indico and enable the necessary Postgres
extensions (which can only be done by the Postgres superuser).

.. code-block:: shell

    su - postgres -c 'createuser indico'
    su - postgres -c 'createdb -O indico indico'
    su - postgres -c 'psql indico -c "CREATE EXTENSION unaccent; CREATE EXTENSION pg_trgm;"'

.. important::

    Do not forget to setup a cronjob that creates regular database
    backups once you start using Indico in production!


3. Configure uWSGI & Apache
---------------------------

The default uWSGI and Apache configuration files should work fine in
most cases.

.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        cat > /etc/uwsgi-indico.ini <<'EOF'
        [uwsgi]
        uid = indico
        gid = apache
        umask = 027

        processes = 4
        enable-threads = true
        chmod-socket = 770
        socket = /opt/indico/web/uwsgi.sock
        stats = /opt/indico/web/uwsgi-stats.sock
        protocol = uwsgi

        master = true
        auto-procname = true
        procname-prefix-spaced = indico
        disable-logging = true

        single-interpreter = true

        touch-reload = /opt/indico/web/indico.wsgi
        wsgi-file = /opt/indico/web/indico.wsgi
        virtualenv = /opt/indico/.venv

        vacuum = true
        buffer-size = 20480
        memory-report = true
        max-requests = 2500
        harakiri = 900
        harakiri-verbose = true
        reload-on-rss = 2048
        evil-reload-on-rss = 8192
        EOF

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        cat > /etc/uwsgi-indico.ini <<'EOF'
        [uwsgi]
        uid = indico
        gid = www-data
        umask = 027

        processes = 4
        enable-threads = true
        chmod-socket = 770
        chown-socket = indico:www-data
        socket = /opt/indico/web/uwsgi.sock
        stats = /opt/indico/web/uwsgi-stats.sock
        protocol = uwsgi

        master = true
        auto-procname = true
        procname-prefix-spaced = indico
        disable-logging = true

        single-interpreter = true

        touch-reload = /opt/indico/web/indico.wsgi
        wsgi-file = /opt/indico/web/indico.wsgi
        virtualenv = /opt/indico/.venv

        vacuum = true
        buffer-size = 20480
        memory-report = true
        max-requests = 2500
        harakiri = 900
        harakiri-verbose = true
        reload-on-rss = 2048
        evil-reload-on-rss = 8192
        EOF

We also need a systemd unit to start uWSGI.

.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        cat > /etc/systemd/system/indico-uwsgi.service <<'EOF'
        [Unit]
        Description=Indico uWSGI
        After=network.target

        [Service]
        ExecStart=/opt/indico/.venv/bin/uwsgi --ini /etc/uwsgi-indico.ini
        ExecReload=/bin/kill -HUP $MAINPID
        Restart=always
        SyslogIdentifier=indico-uwsgi
        User=indico
        Group=apache
        UMask=0027
        Type=notify
        NotifyAccess=all
        KillMode=mixed
        KillSignal=SIGQUIT
        TimeoutStopSec=300

        [Install]
        WantedBy=multi-user.target
        EOF

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        cat > /etc/systemd/system/indico-uwsgi.service <<'EOF'
        [Unit]
        Description=Indico uWSGI
        After=network.target

        [Service]
        ExecStart=/opt/indico/.venv/bin/uwsgi --ini /etc/uwsgi-indico.ini
        ExecReload=/bin/kill -HUP $MAINPID
        Restart=always
        SyslogIdentifier=indico-uwsgi
        User=indico
        Group=www-data
        UMask=0027
        Type=notify
        NotifyAccess=all
        KillMode=mixed
        KillSignal=SIGQUIT
        TimeoutStopSec=300

        [Install]
        WantedBy=multi-user.target
        EOF


.. note::

    Replace ``YOURHOSTNAME`` in the next files with the hostname on which
    your Indico instance should be available, e.g. ``indico.yourdomain.com``


.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        cat > /etc/httpd/conf.d/indico-sslredir.conf <<'EOF'
        <VirtualHost *:80>
            ServerName YOURHOSTNAME
            RewriteEngine On
            RewriteRule ^(.*)$ https://%{HTTP_HOST}$1 [R=301,L]
        </VirtualHost>
        EOF

        cat > /etc/httpd/conf.d/indico.conf <<'EOF'
        <VirtualHost *:443>
            ServerName YOURHOSTNAME
            DocumentRoot "/var/empty/apache"

            SSLEngine               on
            SSLCertificateFile      /etc/ssl/indico/indico.crt
            SSLCertificateChainFile /etc/ssl/indico/indico.crt
            SSLCertificateKeyFile   /etc/ssl/indico/indico.key

            SSLProtocol             all -SSLv3 -TLSv1 -TLSv1.1
            SSLCipherSuite          ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384
            SSLHonorCipherOrder     off
            SSLSessionTickets       off

            XSendFile on
            XSendFilePath /opt/indico
            CustomLog /opt/indico/log/apache/access.log combined
            ErrorLog /opt/indico/log/apache/error.log
            LogLevel error
            ServerSignature Off

            <If "%{HTTP_HOST} != 'YOURHOSTNAME'">
                Redirect 301 / https://YOURHOSTNAME/
            </If>

            AliasMatch "^/(images|fonts)(.*)/(.+?)(__v[0-9a-f]+)?\.([^.]+)$" "/opt/indico/web/static/$1$2/$3.$5"
            AliasMatch "^/(css|dist|images|fonts)/(.*)$" "/opt/indico/web/static/$1/$2"
            Alias /robots.txt /opt/indico/web/static/robots.txt

            SetEnv UWSGI_SCHEME https
            ProxyPass / unix:/opt/indico/web/uwsgi.sock|uwsgi://localhost/

            <Directory /opt/indico>
                AllowOverride None
                Require all granted
            </Directory>
        </VirtualHost>
        EOF

    Now enable the uwsgi proxy module in apache:

    .. code-block:: shell

        echo 'LoadModule proxy_uwsgi_module modules/mod_proxy_uwsgi.so' > /etc/httpd/conf.modules.d/proxy_uwsgi.conf

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        cat > /etc/apache2/sites-available/indico-sslredir.conf <<'EOF'
        <VirtualHost *:80>
            ServerName YOURHOSTNAME
            RewriteEngine On
            RewriteRule ^(.*)$ https://%{HTTP_HOST}$1 [R=301,L]
        </VirtualHost>
        EOF

        cat > /etc/apache2/sites-available/indico.conf <<'EOF'
        <VirtualHost *:443>
            ServerName YOURHOSTNAME
            DocumentRoot "/var/empty/apache"
            Protocols h2 http/1.1

            SSLEngine             on
            SSLCertificateFile    /etc/ssl/indico/indico.crt
            SSLCertificateKeyFile /etc/ssl/indico/indico.key

            SSLProtocol           all -SSLv3 -TLSv1 -TLSv1.1
            SSLCipherSuite        ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384
            SSLHonorCipherOrder   off
            SSLSessionTickets     off

            XSendFile on
            XSendFilePath /opt/indico
            CustomLog /opt/indico/log/apache/access.log combined
            ErrorLog /opt/indico/log/apache/error.log
            LogLevel error
            ServerSignature Off

            <If "%{HTTP_HOST} != 'YOURHOSTNAME'">
                Redirect 301 / https://YOURHOSTNAME/
            </If>

            AliasMatch "^/(images|fonts)(.*)/(.+?)(__v[0-9a-f]+)?\.([^.]+)$" "/opt/indico/web/static/$1$2/$3.$5"
            AliasMatch "^/(css|dist|images|fonts)/(.*)$" "/opt/indico/web/static/$1/$2"
            Alias /robots.txt /opt/indico/web/static/robots.txt

            SetEnv UWSGI_SCHEME https
            ProxyPass / unix:/opt/indico/web/uwsgi.sock|uwsgi://localhost/

            <Directory /opt/indico>
                AllowOverride None
                Require all granted
            </Directory>
        </VirtualHost>
        EOF

    Now enable the necessary modules and the indico site in apache:

    .. code-block:: shell

        a2enmod proxy_uwsgi rewrite ssl xsendfile
        a2dissite 000-default
        a2ensite indico indico-sslredir


4. Create a TLS Certificate
---------------------------

First, create the folders for the certificate/key and set restrictive
permissions on them:

.. code-block:: shell

    mkdir /etc/ssl/indico
    chown root:root /etc/ssl/indico/
    chmod 700 /etc/ssl/indico

If you are just trying out Indico you can simply use a self-signed
certificate (your browser will show a warning which you will have
to confirm when accessing your Indico instance for the first time).


.. note::

    Do not forget to replace ``YOURHOSTNAME`` with the same value
    you used above

.. code-block:: shell

    openssl req -x509 -nodes -newkey rsa:4096 -subj /CN=YOURHOSTNAME -keyout /etc/ssl/indico/indico.key -out /etc/ssl/indico/indico.crt


While a self-signed certificate works for testing, it is not suitable
for a production system.  You can either buy a certificate from any
commercial certification authority or get a free one from
`Let's Encrypt`_.


.. note::

    There's an optional step later in this guide to get a certificate
    from Let's Encrypt. We can't do it right now since the Apache
    config references a directory yet to be created, which prevents
    Apache from starting.


.. _apache-selinux:

5. Configure SELinux
--------------------

.. tab:: AlmaLinux / RockyLinux

    Indico works fine with SELinux enabled, but you need to load a custom
    SELinux module to tell SELinux about Indico's files and how they
    should be handled.

    .. code-block:: shell

        cat > /tmp/indico.cil <<'EOF'
        ; define custom type that logrotate can access
        (type indico_log_t)
        (typeattributeset file_type (indico_log_t))
        (typeattributeset logfile (indico_log_t))
        (roletype object_r indico_log_t)

        ; allow logrotate to reload systemd services
        (allow logrotate_t init_t (service (start)))
        (allow logrotate_t policykit_t (dbus (send_msg)))
        (allow policykit_t logrotate_t (dbus (send_msg)))

        ; make sure the uwsgi socket is writable by the webserver
        (typetransition unconfined_service_t usr_t sock_file "uwsgi.sock" httpd_sys_rw_content_t)
        (filecon "/opt/indico/web/uwsgi\.sock" socket (system_u object_r httpd_sys_rw_content_t ((s0)(s0))))

        ; allow containers (podman/texlive) to write to our tmp/cache dir, and still let the web server read from there
        (type indico_tmp_t)
        (typeattributeset file_type (indico_tmp_t))
        (roletype object_r indico_tmp_t)
        (allow container_t indico_tmp_t (dir (create read write add_name remove_name search getattr open rmdir)))
        (allow container_t indico_tmp_t (file (create read write append getattr open link rename unlink map)))
        (allow container_t indico_tmp_t (lnk_file (create read write append getattr open unlink map)))
        (allow httpd_t indico_tmp_t (file (read getattr open map)))
        (filecon "/opt/indico/tmp(/.*)?" any (system_u object_r indico_tmp_t ((s0)(s0))))
        (filecon "/opt/indico/cache(/.*)?" any (system_u object_r indico_tmp_t ((s0)(s0))))

        ; let apache connect to uwsgi
        (allow httpd_t unconfined_service_t (unix_stream_socket (connectto)))

        ; set proper types for our log dirs
        (filecon "/opt/indico/log(/.*)?" any (system_u object_r indico_log_t ((s0)(s0))))
        (filecon "/opt/indico/log/apache(/.*)?" any (system_u object_r httpd_log_t ((s0)(s0))))
        EOF
        semodule -i /tmp/indico.cil

.. tab:: Debian / Ubuntu

    SELinux is not enabled by default on Debian / Ubuntu, so you can skip this step.


6. Install Indico
-----------------

Celery runs as a background daemon. Add a systemd unit file for it:

.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        cat > /etc/systemd/system/indico-celery.service <<'EOF'
        [Unit]
        Description=Indico Celery
        After=network.target

        [Service]
        ExecStart=/opt/indico/.venv/bin/indico celery worker -B
        Restart=always
        SyslogIdentifier=indico-celery
        User=indico
        Group=apache
        UMask=0027
        Type=simple
        KillMode=mixed
        TimeoutStopSec=300

        [Install]
        WantedBy=multi-user.target
        EOF

        systemctl daemon-reload

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        cat > /etc/systemd/system/indico-celery.service <<'EOF'
        [Unit]
        Description=Indico Celery
        After=network.target

        [Service]
        ExecStart=/opt/indico/.venv/bin/indico celery worker -B
        Restart=always
        SyslogIdentifier=indico-celery
        User=indico
        Group=www-data
        UMask=0027
        Type=simple
        KillMode=mixed
        TimeoutStopSec=300

        [Install]
        WantedBy=multi-user.target
        EOF

        systemctl daemon-reload


Now create a user that will be used to run Indico and switch to it:

.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        useradd -rm -g apache -d /opt/indico -s /bin/bash indico
        su - indico

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        useradd -rm -g www-data -d /opt/indico -s /bin/bash indico
        su - indico

The first thing to do is installing pyenv - we use it to install the latest Python version
as not all Linux distributions include it and like this Indico can benefit from the latest
Python features.

.. code-block:: shell

    curl -L https://github.com/pyenv/pyenv-installer/raw/master/bin/pyenv-installer | bash

    cat >> ~/.bashrc <<'EOF'
    export PATH="/opt/indico/.pyenv/bin:$PATH"
    eval "$(pyenv init --path)"
    eval "$(pyenv init -)"
    EOF

    source ~/.bashrc

You are now ready to install Python 3.12:

.. code-block:: shell

    pyenv install 3.12
    pyenv global 3.12

This may take a while since pyenv needs to compile the specified Python version. Once done, you
may want to use ``python -V`` to confirm that you are indeed using the version you just installed.

You are now ready to install Indico:

.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        python -m venv --upgrade-deps --prompt indico ~/.venv
        source ~/.venv/bin/activate
        export PATH="$PATH:/usr/pgsql-16/bin"
        echo 'source ~/.venv/bin/activate' >> ~/.bashrc
        pip install setuptools wheel
        pip install uwsgi
        pip install indico

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        python -m venv --upgrade-deps --prompt indico ~/.venv
        source ~/.venv/bin/activate
        echo 'source ~/.venv/bin/activate' >> ~/.bashrc
        pip install setuptools wheel
        pip install uwsgi
        pip install indico


7. Configure Indico
-------------------

Once Indico is installed, you can run the configuration wizard.  You can
keep the defaults for most options, but make sure to use ``https://YOURHOSTNAME``
when prompted for the Indico URL. Also specify valid email addresses when asked
and enter a valid SMTP server Indico can use to send emails.  When asked for the
default timezone make sure this is the main time zone used in your Indico instance.

.. code-block:: shell

    indico setup wizard


Now finish setting up the directory structure and permissions:

.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        mkdir ~/log/apache
        chmod go-rwx ~/* ~/.[^.]*
        chmod 710 ~/ ~/archive ~/cache ~/log ~/tmp
        chmod 750 ~/web ~/.venv
        chmod g+w ~/log/apache
        restorecon -R ~/
        echo -e "\nSTATIC_FILE_METHOD = 'xsendfile'" >> ~/etc/indico.conf

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        mkdir ~/log/apache
        chmod go-rwx ~/* ~/.[^.]*
        chmod 710 ~/ ~/archive ~/cache ~/log ~/tmp
        chmod 750 ~/web ~/.venv
        chmod g+w ~/log/apache
        echo -e "\nSTATIC_FILE_METHOD = 'xsendfile'" >> ~/etc/indico.conf


8. Create database schema
-------------------------

Finally, you can create the database schema and switch back to *root*:

.. code-block:: shell

    indico db prepare
    exit


9. Launch Indico
----------------

You can now start Indico and set it up to start automatically when the
server is rebooted:

.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        systemctl restart httpd.service indico-celery.service indico-uwsgi.service
        systemctl enable httpd.service postgresql-16.service redis.service indico-celery.service indico-uwsgi.service

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        systemctl restart apache2.service indico-celery.service indico-uwsgi.service
        systemctl enable apache2.service postgresql.service redis-server.service indico-celery.service indico-uwsgi.service


10. Optional: Get a Certificate from Let's Encrypt
--------------------------------------------------

To avoid ugly TLS warnings in your browsers, the easiest option is to
get a free certificate from Let's Encrypt. We also enable the cronjob
to renew it automatically:


.. tab:: AlmaLinux / RockyLinux

    .. code-block:: shell

        dnf install -y certbot python3-certbot-apache
        certbot --apache --no-redirect --staple-ocsp -d YOURHOSTNAME
        rm -f /etc/ssl/indico/indico.*
        systemctl start certbot-renew.timer
        systemctl enable certbot-renew.timer

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        apt install -y certbot python3-certbot-apache
        certbot --apache --no-redirect --staple-ocsp -d YOURHOSTNAME
        rm -f /etc/ssl/indico/indico.*
        systemctl start certbot.timer
        systemctl enable certbot.timer


11. Create an Indico user
-------------------------

Access ``https://YOURHOSTNAME`` in your browser and follow the steps
displayed there to create your initial user.


12. Setup LaTeX PDF generation (optional)
-----------------------------------------

Follow the :ref:`PDF generation guide <pdf_generation>` to setup PDF document
generation in Indico.


.. _apache-shib:

Optional: Shibboleth
--------------------

If your organization uses Shibboleth/SAML-based SSO, follow these steps to use
it in Indico:

1. Install Shibboleth
^^^^^^^^^^^^^^^^^^^^^

.. tab:: AlmaLinux / RockyLinux

    Add the Shibboleth repository:

    .. code-block:: shell

        curl -fsSL -o /etc/yum.repos.d/shibboleth.repo 'https://shibboleth.net/cgi-bin/sp_repo.cgi?platform=rockylinux9'

    Now install Shibboleth itself.  When prompted to accept the GPG key
    of the Shibboleth repo, confirm the prompt.

    .. code-block:: shell

        setsebool httpd_can_network_connect 1
        dnf install -y shibboleth xmltooling-schemas opensaml-schemas

.. tab:: Debian / Ubuntu

    .. code-block:: shell

        apt install -y libapache2-mod-shib
        a2enmod shib

2. Configure Shibboleth
^^^^^^^^^^^^^^^^^^^^^^^

This is outside the scope of this documentation and depends on your
environment (Shibboleth, SAML, ADFS, etc).  Please contact whoever
runs your SSO infrastructure if you need assistance.

3. Enable Shibboleth in Apache
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. tab:: AlmaLinux / RockyLinux

    Add the following code to your ``/etc/httpd/conf.d/indico.conf`` right
    before the ``AliasMatch`` lines:

    .. code-block:: apache

        <LocationMatch "^(/Shibboleth\.sso|/login/shib-sso/shibboleth)">
            AuthType shibboleth
            ShibRequestSetting requireSession 1
            ShibExportAssertion Off
            Require valid-user
        </LocationMatch>

.. tab:: Debian / Ubuntu

    Add the following code to your ``/etc/apache2/sites-available/indico.conf``
    right before the ``AliasMatch`` lines:

    .. code-block:: apache

        <LocationMatch "^(/Shibboleth\.sso|/login/shib-sso/shibboleth)">
            AuthType shibboleth
            ShibRequestSetting requireSession 1
            ShibExportAssertion Off
            Require valid-user
        </LocationMatch>


4. Enable Shibboleth in Indico
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: _sso_indico.rst


.. _Let's Encrypt: https://letsencrypt.org/
