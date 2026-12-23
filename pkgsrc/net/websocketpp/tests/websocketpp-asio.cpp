// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
// Compile with the target compiler, -DASIO_STANDALONE and -fsyntax-only.
#include <websocketpp/config/asio_no_tls.hpp>
#include <websocketpp/server.hpp>

int main()
{
    websocketpp::server<websocketpp::config::asio> server;
    server.set_open_handler([](websocketpp::connection_hdl) {});
    server.set_message_handler([](websocketpp::connection_hdl,
                                  websocketpp::server<websocketpp::config::asio>::message_ptr) {});
    server.init_asio();
    server.start_perpetual();
    server.stop_perpetual();
    server.listen(0);
    server.stop_listening();
    server.reset();
    server.stop();
    return 0;
}
