{ The keyboard of the original: every order is a line of the input. }
unit HistTTY;
interface
uses Objects, StrColl, TeleType;
type
  PHistColl = ^THistColl;
  THistColl = object(TStrCollection)
  end;
  PHistTTY = ^THistTTY;
  THistTTY = object(TeleT)
    function Receive: string; virtual;
    procedure SetHistory(aHist: PHistColl); virtual;
  end;
implementation
{ #30 tells that it waits for an order; without more of them, it ends. }
function THistTTY.Receive: string;
var
  s: string;
begin
  writeln(#30);
  flush(output);
  if eof then halt(0);
  readln(s);
  Receive := s;
end;
procedure THistTTY.SetHistory(aHist: PHistColl); begin end;
end.
