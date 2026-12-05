"""
            How to Use

    1.
        SimpleWebServer$ python3 main.py          (optional: python3 main.py <port>)

    2.  Use nc as the client

        $ echo -e "GET / HTTP/1.1\r\nConnection: close\r\n\r\n" | nc localhost 8080

        HTTP/1.1 200 OK
        Server: Apache
        Connection: close
        Content-Type: text/html
        Content-Length: 134

        <html>
        <head>
        <meta http-equiv="refresh" content="1"></head>
        <body>
        <h1> Hello. Your ticket number is 00000015. </h1>
        </body>
        </html>

    3.  Open a browser as the client

        http://localhost:8080

    Python port: BSD sockets via the socket module, pthreads via the threading module.
                                                            COMP9024
"""
import signal
import socket
import sys
import threading
from typing import NoReturn, Optional

from stack import Stack, create_stack, release_stack, stack_is_empty, stack_pop, stack_push

SERVER_PORT = 8080
# MAX_PENDING = 10
BUFFER_SIZE = 1024

# mutual exclusive
counter_mutex = threading.Lock()
# ticket counter
counter = 0

# mutual exclusive
stack_mutex = threading.Lock()

p_stack: Optional[Stack] = None


def write_one_line(client_sock: socket.socket, msg: str) -> None:
    client_sock.sendall(msg.encode() + b"\r\n")


def do_error(msg: str, err: Optional[OSError] = None) -> NoReturn:
    # C: perror(msg)
    print(f"{msg}: {err.strerror if err else ''}", file=sys.stderr)
    if p_stack is not None:
        release_stack(p_stack)
    sys.exit(255)  # C: exit(-1)


CONTENT_LENGTH_HEADER = 128


def run(client_sock: socket.socket) -> None:
    """
        Chrome will send two HTTP requests:

        Favorite icon

            GET /favicon.ico HTTP/1.1

        Default URL

            GET / HTTP/1.1

        We only handle the default URL in this simple web server.
    """
    global counter
    default_request = b"GET / HTTP/1.1"
    try:
        input_buf = client_sock.recv(BUFFER_SIZE)
        is_default_url = input_buf.startswith(default_request)

        ticket_num = 0

        # 1. HTTP response line
        if is_default_url:
            write_one_line(client_sock, "HTTP/1.1 200 OK")
            with counter_mutex:
                counter += 1
                ticket_num = counter
        else:
            write_one_line(client_sock, "HTTP/1.1 404 Not Found")

        # 2. HTTP response headers
        write_one_line(client_sock, "Server: Apache")
        write_one_line(client_sock, "Connection: close")
        write_one_line(client_sock, "Content-Type: text/html")
        if is_default_url:
            response_buf = ("<html>\n"
                            "<head>\n"
                            "<meta http-equiv=\"refresh\" content=\"1\">"
                            "</head>\n"
                            "<body>\n"
                            f"<h1> Hello. Your ticket number is {ticket_num:08d}. </h1>\n"
                            "</body>\n"
                            "</html>\n")
        else:
            response_buf = ("<html>\n"
                            "<head>\n"
                            "</head>\n"
                            "<body>\n"
                            "<h1> 404 Not Found </h1>\n"
                            "</body>\n"
                            "</html>\n")
        length_header = f"Content-Length: {len(response_buf.encode())}"
        write_one_line(client_sock, length_header)
        client_sock.sendall(b"\r\n")

        # 3. HTTP response body
        write_one_line(client_sock, response_buf)
    except OSError:
        # C ignores write() errors (SIGPIPE is ignored)
        pass
    finally:
        # close the socket
        client_sock.close()

    tid = threading.current_thread()
    with stack_mutex:
        # Output the HTTP request from the browser
        # print(input_buf.decode(errors="replace"))
        stack_push(p_stack, tid)


def main() -> int:
    global p_stack
    port = int(sys.argv[1]) if len(sys.argv) > 1 else SERVER_PORT
    # ignore the SIGPIPE signal (Python already does this by default; kept for clarity)
    signal.signal(signal.SIGPIPE, signal.SIG_IGN)

    # create a data stack to store the threads that have finished
    p_stack = create_stack()

    try:
        serv_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    except OSError as e:
        do_error("socket() failed", e)

    # SO_REUSEADDR
    #   https://stackoverflow.com/questions/3229860/what-is-the-meaning-of-so-reuseaddr-setsockopt-option-linux
    try:
        serv_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    except OSError as e:
        do_error("setsockopt() failed", e)

    try:
        serv_sock.bind(("0.0.0.0", port))  # INADDR_ANY
    except OSError as e:
        do_error("bind() failed", e)

    try:
        serv_sock.listen(socket.SOMAXCONN)
    except OSError as e:
        do_error("listen() failed", e)

    while True:
        try:
            client_sock, client_addr = serv_sock.accept()
        except OSError as e:
            print(f"accept() failed: {e.strerror}", file=sys.stderr)
            continue
        # Handle the HTTP request in a worker thread
        worker = threading.Thread(target=run, args=(client_sock,))
        try:
            worker.start()
        except RuntimeError as e:
            do_error(f"pthread_create() failed: {e}")
        # call join() to do some clean-up operations for the threads that have finished
        with stack_mutex:
            while not stack_is_empty(p_stack):
                tid = stack_pop(p_stack)
                tid.join()
            # print(f"Hello: {client_addr[0]}/{client_addr[1]}")

    release_stack(p_stack)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
