{ UTIL.PAS without what only DOS has: the handlers of Ctrl-Break and errors.
  There is memory enough, and a half is rounded up as Turbo Pascal did:
  Free Pascal goes to the even number. }
unit Util;
interface
function Upper(st: string): string;
function MemAvail: longint;
function Round(x: real): longint;
implementation
function Round(x: real): longint; begin Round := trunc(x + 0.5) end;
function MemAvail: longint; begin MemAvail := MaxLongint end;
function Upper(st: string): string;
var
  i: byte;
  s: string;
begin
  s := '';
  for i := 1 to length(st) do
    s := s + upcase(st[i]);
  Upper := s;
end;
end.
